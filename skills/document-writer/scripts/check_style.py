#!/usr/bin/env python3
"""Chấm trình bày .docx theo luật: chữ đen trắng, căn lề, thụt dòng, bảng, hình, ngoặc tròn. Trừ điểm từ 100.

  python3 check_style.py out.docx --profile office/general --notebook output/figures.ipynb
  python3 check_style.py out.docx --strict        # mã thoát 1 nếu còn lỗi CAO hoặc dưới mức đạt

Luật nằm ở evaluation/rules.json; đổi cho riêng mình bằng evaluation.py. Hình trên bìa (trước đề mục cấp 1 đầu tiên)
không bị xét, vì thường là logo. Script không đọc được chữ trong ảnh: hình không từ notebook thì phải xem bằng mắt.
"""
import argparse
import base64
import colorsys
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from check_text import ngoac
from docx_reader import Doan, Docx, LoiTep, bat, gia_tri, w
from evaluation import nap_luat
from inspect_docx import CANH, DON_CACH, co_dau_cam, co_hang_dau, khung_hien, la_bo_cuc, lech_doan, nap_mau, phan_loai, rong_trang, uoc_dong

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PHAN_CHU = r"word/(?:document|header\d*|footer\d*|footnotes|endnotes)\.xml"
NHAN_DAI = 40  # nhãn trục, tên khối dài hơn mức này là lời giải thích
VE_CHU = (r"plt\.title\s*\(|\.set_title\s*\(|\.suptitle\s*\(|\.figtext\s*\(|\.annotate\s*\((?!\s*(?:\"\"|'')\s*,)|[(,]\s*title\s*=(?!=)"
          r"|\.(?:text|set_[xy]label|[xy]label)\s*\([^\n]*?(?:\"[^\"\n]{%d,}\"|'[^'\n]{%d,}')" % (NHAN_DAI, NHAN_DAI))

# màu của chữ trong hình; facecolor, edgecolor của khối thì được phép
CHU_MAU = (r"\.(?:text|set_[xy]label|[xy]label|tick_params|legend|bar_label)\s*\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*?(?<![a-z_])(?:color|labelcolor|colors|c)\s*=\s*"
           r"[\"'](?!black|white|k[\"']|w[\"']|0[\"']|1[\"']|#000|#fff|#FFF)")
SO_DO = r"\bso_do\s*\(|\.annotate\s*\(\s*(?:\"\"|'')|\bFancyArrow|\.arrow\s*\("
DANH_SO = r"[\"'](?:\(?\d{1,2}[.):]\s*[^\W\d]|(?i:GĐ|giai đoạn|bước|step|phase)\s*\d)[^\"'\n]*"


def loai_mau(r, g, b):
    """'xanh' (xanh dương), 'mau' (màu khác) hoặc None nếu là đen, trắng, xám."""
    if max(r, g, b) - min(r, g, b) < 24:
        return None
    return "xanh" if 0.5 < colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[0] < 0.74 else "mau"


def loai_hex(h):
    return loai_mau(*bytes.fromhex(h)) if re.fullmatch(r"[0-9A-Fa-f]{6}", h or "") else None


def mau_chu(d, x, r):
    """Màu chữ đang có hiệu lực, tính cả kiểu ký tự (ví dụ Hyperlink)."""
    rp = r.find(w("rPr"))
    nut = rp.find(w("color")) if rp is not None else None
    if nut is None and rp is not None and rp.find(w("rStyle")) is not None:
        nut = next((k["rPr"].find(w("color")) for k in d.chuoi_kieu(gia_tri(rp.find(w("rStyle"))))
                    if k["rPr"] is not None and k["rPr"].find(w("color")) is not None), None)
    return gia_tri(x.rp(r, "color") if nut is None else nut, mac_dinh="auto")


def cac_phan(d):
    """(tên phần, các đoạn) của thân bài, đầu trang, chân trang, chú thích cuối trang."""
    for n in sorted(d.ten):
        if re.fullmatch(PHAN_CHU, n):
            yield n, d.doan if n == "word/document.xml" else [Doan(d, i, p) for i, p in enumerate(d._cac_p(d.xml(n)))]


def het_bia(d):
    return next((x.so for x in d.doan if x.cap_de_muc() == 1 and x.chu.strip()), 0)


def co_than(d):
    """Cỡ chữ của phần lớn thân bài."""
    dem = Counter()
    for x in d.doan:
        if not x.trong_bang and not x.cap_de_muc():
            for r in x.run:
                dem[x.co_chu(r)] += len(x.chu_cua(r))
    dem.pop(None, None)
    return dem.most_common(1)[0][0] if dem else None


# Các dòng Nghị định 30/2020/NĐ-CP bắt buộc in nghiêng dù cỡ chữ nhỏ hơn thân bài: nơi nhận, địa danh và ngày tháng, dòng kèm theo của phụ lục.
NGHIENG_DUNG = re.compile(r"(?i)^(?:nơi nhận|\(?kèm theo\b|(?=.{0,80}$)[^,.;]{2,40}, ngày\b.{0,14}tháng\b.{0,14}năm\b)")


def la_nghieng_nho(x, r, co):
    return bool(co and x.chu_cua(r).strip() and bat(x.rp(r, "i")) and (x.co_chu(r) or co) < co and not NGHIENG_DUNG.match(x.chu.strip()))


def ma_luoi(d):
    return next((m for m, k in d._kieu.items() if (k["ten"] or "").lower() == "table grid"), None)


def bang_lech(d, t):
    """Lý do bảng không phải Table Grid trơn, hoặc None."""
    if gia_tri(t.find(f"{w('tblPr')}/{w('tblStyle')}")) != (ma_luoi(d) or "?"):
        return "không dùng kiểu Table Grid"
    if t.find(f"{w('tblPr')}/{w('tblBorders')}") is not None or next(t.iter(w("tcBorders")), None) is not None:
        return "viền đặt riêng"
    if any((s.get(w("fill")) or "auto").upper() not in ("AUTO", "FFFFFF") for s in t.iter(w("shd"))):
        return "có tô nền"
    return None


def cot_cua(t):
    """[(hàng, cột, ô)] có tính ô gộp ngang."""
    for i, h in enumerate(t.findall(w("tr"))):
        k = 0
        for o in h.findall(w("tc")):
            yield i, k, o
            k += int(gia_tri(o.find(f"{w('tcPr')}/{w('gridSpan')}"), mac_dinh="1"))


def can_o(d, t, luat):
    """{ô: cách căn}. Hàng đầu, cột số, cột chữ ngắn căn giữa; số dài căn phải để so được hàng; còn lại căn trái."""
    o = list(cot_cua(t))
    x_cua = {id(x.p): x for x in d.doan}
    chu = lambda n: " ".join(x_cua[id(p)].chu.strip() for p in n.iter(w("p")) if id(p) in x_cua).strip()

    co_dau = co_hang_dau(d, t)
    cot = {}
    for i, k, n in o:
        if (i or not co_dau) and chu(n):
            cot.setdefault(k, []).append(chu(n))
    kieu = {}
    for k, v in cot.items():
        dai, so = max(map(len, v)), all(re.fullmatch(r"[\s\d.,%+\-−–/:≈<>]*\d[\s\d.,%+\-−–/:]*|[-–]", c) for c in v)
        ma = all(re.fullmatch(r"[A-Z]{0,4}\d{1,4}", c) for c in v)
        kieu[k] = "right" if so and dai > luat["so_dai"] else "center" if so or ma or k and dai <= luat["ngan"] else "left"
    return {n: "center" if co_dau and i == 0 else kieu.get(k, "left") for i, k, n in o}


def lech_o(d, t, luat):
    """[(ô, đoạn, cách căn cần có)] của các ô căn sai. Bỏ qua ô chứa danh sách."""
    x_cua, ra = {id(x.p): x for x in d.doan}, []
    for n, can in can_o(d, t, luat).items():
        for p in n.findall(w("p")):
            x = x_cua.get(id(p))
            if x is None or not x.chu.strip() or x.danh_sach():
                continue
            nay = gia_tri(x.pp("jc"), mac_dinh="left")
            if {"start": "left", "end": "right"}.get(nay, nay) != can:
                ra.append((n, x, can))
    return ra


def co_lan_lon(d, t):
    """[(đoạn, cỡ, cỡ chung)] của các đoạn khác cỡ với phần lớn cùng cột, tính từ hàng thứ hai. Hay gặp khi dán chữ vào ô."""
    x_cua, cot, ra = {id(x.p): x for x in d.doan}, {}, []
    for i, k, n in cot_cua(t):
        for x in (x_cua[id(p)] for p in n.iter(w("p")) if i and id(p) in x_cua):
            for r in x.run:
                if (c := len(x.chu_cua(r).strip())) and x.co_chu(r):
                    cot.setdefault(k, []).append((x, x.co_chu(r), c))
    for v in cot.values():
        dem = Counter()
        for _, co, c in v:
            dem[co] += c
        chung = dem.most_common(1)[0][0]
        ra += {x.so: (x, co, chung) for x, co, _ in v if co != chung}.values()
    return ra


def cach(x, phia="before", kieu_bang=None):
    """Khoảng trống phía trên (before) hoặc dưới (after) đoạn, tính bằng twip."""
    for g in [x.pPr, *(k["pPr"] for k in x.chuoi), kieu_bang, x.doc._mac_dinh[0]]:
        n = g.find(w("spacing")) if g is not None else None
        if n is not None and n.get(w(phia)):
            return int(float(n.get(w(phia))))
    return 0


def rong_o(d, t):
    """{ô: bề rộng tính bằng twip}. Không ghi trong tệp thì chia đều."""
    luoi = [int(float(g.get(w("w"), "0"))) for g in t.findall(f"{w('tblGrid')}/{w('gridCol')}")]
    ra = {}
    so_cot = max((k for _, k, _ in cot_cua(t)), default=0) + 1
    for _, k, n in cot_cua(t):
        r, gop = n.find(f"{w('tcPr')}/{w('tcW')}"), int(gia_tri(n.find(f"{w('tcPr')}/{w('gridSpan')}"), mac_dinh="1"))
        ghi = int(float(r.get(w("w"), "0"))) if r is not None and r.get(w("type")) == "dxa" else 0
        ra[n] = ghi or sum(luoi[k:k + gop]) or rong_trang(d) // so_cot * gop
    return ra


def o_can_giua(d, t, luat):
    """(các ô nên đưa về giữa theo chiều dọc, số ô nhìn thấy lệch).

    Mặc định là giữa. Có hàng chứa từ hai ô nhiều dòng trở lên, hoặc một ô rất dài, thì thân bảng để ở trên cho người đọc
    bắt đầu từ cùng một dòng. Ô đã được đặt giữa hoặc dưới thì là chủ ý, không đụng tới.
    """
    x_cua, rong = {x.p: x for x in d.doan}, rong_o(d, t)
    dong = {n: sum(uoc_dong(x_cua[p], rong[n] - 216) for p in n.iter(w("p")) if p in x_cua) for n in rong}
    dau, hang = co_hang_dau(d, t), {}
    for i, _, n in cot_cua(t):
        hang.setdefault(i, []).append(n)
    than = [h for i, h in hang.items() if i or not dau]
    song_song = any(sum(dong[n] >= luat["dong_dai"] for n in h) >= 2 or max(dong[n] for n in h) >= luat["rat_dai"] for h in than)
    ra, lech = [], 0
    for i, h in hang.items():
        if song_song and not (dau and i == 0):
            continue
        tren = [n for n in h if gia_tri(n.find(f"{w('tcPr')}/{w('vAlign')}"), mac_dinh="top") == "top"]
        ra += tren
        cao = max(dong[n] for n in h)
        lech += sum(any(p in x_cua and x_cua[p].chu.strip() for p in n.iter(w("p"))) and dong[n] < cao for n in tren)
    return ra, lech


def lech_dem(d, t):
    """[(đoạn đầu, đoạn cuối)] của các ô có khoảng trống trên và dưới chữ chênh nhau, làm chữ trông không ở giữa."""
    x_cua, ma = {x.p: x for x in d.doan}, gia_tri(t.find(f"{w('tblPr')}/{w('tblStyle')}"))
    kieu = d._kieu.get(ma, {}).get("pPr")
    for n in t.iter(w("tc")):
        x = [x_cua[p] for p in n.findall(w("p")) if p in x_cua]
        if x and any(y.chu.strip() for y in x) and abs(cach(x[0], "before", kieu) - cach(x[-1], "after", kieu)) > 30:
            yield x[0], x[-1]


def xep_dau_cach(d):
    """Các đoạn đặt hai khối chữ cạnh nhau bằng dấu cách hoặc tab. Bỏ qua mục lục, công thức có số, dòng điền tay."""
    for x in d.doan:
        t = x.chu.strip()
        if not x.trong_bang and not re.search(r"\.{4,}|…|_{3,}|\t\s*\(?[\d.]+\)?$", t) and re.search(r"[^\W\d_]{2,}[^\w\s]?(?: {5,}|\t[ \t]*\t)[^\W\d_]{2,}", t):
            yield x


def dinh_bang(d):
    """Các đoạn chữ nằm ngay dưới bảng mà không có khoảng trống: chữ dính vào viền bảng."""
    x_cua, bia, con = {id(x.p): x for x in d.doan}, het_bia(d), [n for n in d.than if n.tag in (w("p"), w("tbl"))]
    for t, n in zip(con, con[1:]):
        x = x_cua.get(id(n))
        if t.tag == w("tbl") and x is not None and x.so >= bia and x.chu.strip() and not la_bo_cuc(d, t) and cach(x) < 60:
            yield x


def diem_anh(b):
    """Tối đa khoảng 300.000 điểm ảnh rải đều, hoặc None nếu máy không có thư viện đọc ảnh."""
    try:
        try:
            import pymupdf as mu
        except ImportError:
            import fitz as mu  # tên cũ của pymupdf
        p = mu.Pixmap(b)
        p = mu.Pixmap(mu.csRGB, p) if p.colorspace is None or p.colorspace.n != 3 else p
        rgb, n = p.samples, p.n
    except Exception:
        try:
            import io

            from PIL import Image
            rgb, n = Image.open(io.BytesIO(b)).convert("RGB").tobytes(), 3
        except Exception:
            return None
    buoc = (len(rgb) // n // 300000 | 1) * n
    return Counter(zip(rgb[0::buoc], rgb[1::buoc], rgb[2::buoc]))


def co_mau(b):
    """Hình có màu hay không; None nếu không đọc được ảnh. Bỏ qua nhiễu dưới 0,03% số điểm."""
    d = diem_anh(b)
    return None if d is None else sum(k for m, k in d.items() if max(m) - min(m) >= 24) > 0.0003 * sum(d.values())


def doc_notebook(tep):
    """(mã băm các ảnh PNG do notebook in ra, {mã lỗi: các dòng mã vi phạm})."""
    anh, loi = set(), dict(chu_trong_hinh=[], chu_mau_trong_hinh=[], so_trong_so_do=[])
    for f in tep:
        nb = json.loads(Path(f).read_text(encoding="utf-8"))
        for o in nb.get("cells", []):
            if o.get("cell_type") != "code":
                continue
            ma = "".join(o.get("source", []))
            tim = lambda mau, chu: [f"{Path(f).name}: {m[0].strip()[:60]}" for m in re.finditer(mau, chu)]
            sach = re.sub(r"(?m)^\s*#[^\n]*|\s# [^\n]*", "", ma)
            loi["chu_trong_hinh"] += tim(VE_CHU, re.sub(r"legend\([^()]*\)", "", sach))
            loi["chu_mau_trong_hinh"] += [x[-60:] for x in tim(CHU_MAU, sach)]
            loi["so_trong_so_do"] += tim(DANH_SO, sach) if re.search(SO_DO, sach) and "def luu(" not in sach else []
            for r in o.get("outputs", []):
                if png := r.get("data", {}).get("image/png"):
                    anh.add(hashlib.sha256(base64.b64decode("".join(png))).hexdigest())
    return anh, loi


def anh_co_san(noi):
    """Mã băm của ảnh người dùng đưa: tệp ảnh, thư mục, hoặc ảnh nằm trong tệp Word, PowerPoint, Excel."""
    ra = set()
    for g in noi:
        g = Path(g)
        for f in ([g] if g.is_file() else sorted(x for x in g.rglob("*") if x.is_file()) if g.is_dir() else []):
            if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".svg", ".emf", ".wmf", ".webp"):
                ra.add(hashlib.sha256(f.read_bytes()).hexdigest())
            elif f.suffix.lower() in (".docx", ".pptx", ".xlsx"):
                try:
                    with zipfile.ZipFile(f) as z:
                        ra |= {hashlib.sha256(z.read(m)).hexdigest() for m in z.infolist() if "/media/" in m.filename and m.file_size <= 50 << 20}
                except (zipfile.BadZipFile, OSError, RuntimeError, NotImplementedError):
                    continue
    return ra


def cac_hinh(d):
    """[(đoạn, tên tệp trong word/)] của hình trong thân bài, theo thứ tự."""
    rel = d.xml("word/_rels/document.xml.rels")
    toi = {r.get("Id"): re.sub(r"^/?(?:word/)?", "", r.get("Target", "")) for r in rel} if rel is not None else {}
    bia, ra = het_bia(d), []
    for x in d.doan:
        for r in x.run if x.so >= bia else []:
            for n in r.iter():
                ma = n.get(R + "embed") if n.tag == A + "blip" else n.get(R + "id") if n.tag.endswith(("}chart", "}imagedata")) else None
                if ma in toi:
                    ra.append((x, toi[ma]))
    return ra


def thieu_loi(d, x):
    """Dưới hình phải có tên hình rồi tới một đoạn văn giải thích."""
    sau = [y for y in d.doan[x.so + 1:] if y.chu.strip() and not y.trong_bang][:3]
    if x.trong_bang or not sau:
        return not sau
    ten = [y for y in sau[:2] if re.match(r"(?:Hình|Biểu đồ|Sơ đồ|Ảnh|Figure)\s*\d", y.chu.strip())]
    return not ten or not any(len(y.chu.split()) >= 12 and y not in ten and not y.cap_de_muc() for y in sau)


def soat_trinh_bay(tep, notebook=(), mau="office/general", luat=None, co_san=()):
    """{mã lỗi: [ví dụ]} theo evaluation/rules.json. Căn lề, thụt dòng so với mẫu trong profiles/."""
    luat = luat or nap_luat(tep)[0]
    q, d, loi = nap_mau(mau), Docx(tep), defaultdict(list)
    try:
        co = co_than(d)
        dem = Counter()
        for x in d.doan:
            for r in x.run:
                dem[x.phong(r)] += len(x.chu_cua(r).strip())
        dem.pop(None, None)
        chinh = max(dem, key=dem.get, default=None)
        for n, doan in cac_phan(d):
            noi = "" if n == "word/document.xml" else f"{Path(n).stem}, "
            for x in doan:
                co_chu = [r for r in x.run if x.chu_cua(r).strip()]
                for m in {m for r in co_chu if (m := mau_chu(d, x, r)).lower() not in ("auto", "000000")}:
                    loi["chu_xanh" if loai_hex(m) == "xanh" else "chu_mau"].append(f"{noi}đoạn {x.so} màu {m}: {x.chu.strip()[:40]}")
                if n == "word/document.xml" and x.so >= het_bia(d):
                    for f in sorted({f for r in co_chu if (f := x.phong(r)) and f != chinh and not re.search(DON_CACH, f)}):
                        loi["phong_lan"].append(f"đoạn {x.so} phông {f}, cả bài {chinh}: {x.chu.strip()[:40]}")
                if co_dau_cam(x):
                    loi["cham_tron"].append(f"{noi}đoạn {x.so}: {x.chu.strip()[:40]}")
                if any(la_nghieng_nho(x, r, co) for r in co_chu):
                    loi["nghieng_nho"].append(f"{noi}đoạn {x.so}: {x.chu.strip()[:40]}")
            b = d.chu(n).decode("utf-8", "replace")
            for m in sorted(set(re.findall(r'<w:(?!color\b|shd\b)\w+ [^<>]*?w:color="([0-9A-Fa-f]{6})"', b)) | set(re.findall(r'<w:shd [^<>]*?w:fill="([0-9A-Fa-f]{6})"', b))):
                if m.upper() not in ("000000", "FFFFFF"):
                    loi["chu_xanh" if loai_hex(m) == "xanh" else "chu_mau"].append(f"{noi}đường kẻ hoặc nền màu {m}")
        bia = het_bia(d)
        so = {x.p: x.so for x in d.doan}
        for i, t in enumerate(d.than.iter(w("tbl")), 1):
            dau = next(t.iter(w("p")), None)
            if khung_hien(d, t):
                loi["khung_hien"].append(f"bảng thứ {i}: {' / '.join(x.chu.strip() for x in d.doan if x.p in set(t.iter(w('p'))) and x.chu.strip())[:60]}")
                continue
            if not la_bo_cuc(d, t, so.get(dau, 0) < bia) and (vi := bang_lech(d, t)):
                loi["bang_khac_luoi"].append(f"bảng thứ {i}: {vi}")
            if so.get(dau, 0) >= bia and not la_bo_cuc(d, t):
                if sai := lech_o(d, t, luat["o_bang"]):
                    n, x, can = sai[0]
                    loi["o_bang"].append(f"bảng thứ {i}: {len(sai)} ô, ví dụ “{x.chu.strip()[:25]}” nên căn {CANH[can]}")
                if lech := o_can_giua(d, t, luat["o_bang"])[1]:
                    loi["o_doc"].append(f"bảng thứ {i}: {lech} ô ngắn nằm sát mép trên cạnh ô nhiều dòng")
                loi["co_o_bang"] += [f"bảng thứ {i}: “{x.chu.strip()[:30]}” cỡ {c:g}, cả cột cỡ {chung:g}" for x, c, chung in co_lan_lon(d, t)]
        for x, loai, cap, _ in phan_loai(d):
            can = (q.get("de_muc", {}).get(str(cap), {}) if cap else q.get("than_bai", {}) if loai == "than_bai" else {}).get("can")
            nay = gia_tri(x.pp("jc"), mac_dinh="left")
            if can and {"start": "left", "end": "right"}.get(nay, nay) != can and (cap or len(x.chu.strip()) > 60):
                loi["can_doan"].append(f"đoạn {x.so} nên căn {CANH[can]}: {x.chu.strip()[:40]}")
        for ma, x, *_ in lech_doan(d, q):
            loi[{"danh_sach": "danh_sach", "cau_dan": "cau_dan_ds"}.get(ma, "thut")].append(f"đoạn {x.so}: {x.chu.strip()[:40] or 'hình'}")
        loi["xep_dau_cach"] = [f"đoạn {x.so}: {' '.join(x.chu.split())[:60]}" for x in xep_dau_cach(d)]
        loi["bang_dinh_chu"] = [f"đoạn {x.so}: {x.chu.strip()[:40]}" for x in dinh_bang(d)]
        anh, trong_hinh = doc_notebook(notebook)
        loi.update(trong_hinh)
        cua_ho = anh_co_san(co_san)
        for i, (x, ten) in enumerate(cac_hinh(d), 1):
            nhan = f"hình thứ {i} ({Path(ten).name})"
            if thieu_loi(d, x):
                loi["hinh_thieu_loi"].append(nhan)
            truoc = next((y for y in reversed(d.doan[:x.so]) if y.chu.strip()), None)
            if truoc is not None and not x.trong_bang and not truoc.chu.strip().endswith(":") and not re.match(r"(?:Hình|Biểu đồ|Sơ đồ|Ảnh)\s", truoc.chu.strip()):
                loi["cau_dan_hinh"].append(f"{nhan}: …{truoc.chu.strip()[-45:]}")
            b = d.chu("word/" + ten) or b""
            if ten.startswith("charts/"):
                loi["hinh_ngoai_notebook"].append(nhan + ", biểu đồ của Word")
                continue
            ma = hashlib.sha256(b).hexdigest()
            if ma in cua_ho:
                continue  # ảnh của người dùng: giữ nguyên, không chấm cách vẽ
            if ma not in anh:
                loi["hinh_ngoai_notebook"].append(nhan)
            elif co_mau(b) is False:
                loi["hinh_khong_mau"].append(nhan)
        k = ngoac([(x.so, x.chu) for x in d.doan if x.chu.strip()], luat["ngoac"])
        loi["ngoac_day"] = [f"đoạn {i}: {n} cặp" for i, n in k["doan_day"]] + [f"{len(c)} đoạn liền nhau đều có ngoặc, từ đoạn {c[0]}" for c in k["lien_tiep"]]
        if k["vuot"]:
            loi["ngoac_day"].append(f"cả bài {k['so_cap']} cặp, {k['tren_1000']}/1.000 chữ (mức {luat['ngoac']['tren_1000']})")
        for ma, k in luat["loi"].items():
            if "mau" in k:  # luật người dùng thêm
                loi[ma] = [f"đoạn {x.so}: …{x.chu[max(0, m.start() - 15):m.end() + 25].strip()}" for x in d.doan for m in re.finditer(k["mau"], x.chu) if m[0]]
    finally:
        d.zip.close()
    return {k: loi[k] for k in luat["loi"] if loi[k]}, luat


def cham(tep, notebook=(), mau="office/general", rieng=None, co_san=()):
    luat, f, doi = nap_luat(tep, rieng)
    loi, luat = soat_trinh_bay(tep, notebook, mau, luat, co_san)
    muc = [dict(ma=k, **{a: luat["loi"][k][a] for a in ("ten", "muc", "sua")}, so=len(v), vi_du=v,
                tru=min(luat["loi"][k]["tru"] * len(v), luat["loi"][k]["toi_da"])) for k, v in loi.items()]
    muc.sort(key=lambda x: (x["muc"] != "CAO", -x["tru"]))
    diem = max(0, 100 - sum(x["tru"] for x in muc))
    return dict(diem=diem, dat=diem >= luat["diem_dat"] and not any(x["muc"] == "CAO" for x in muc), muc_dat=luat["diem_dat"], loi=muc,
                evaluation=dict(tep=str(f), doi=doi) if f else None)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep", type=Path)
    p.add_argument("--notebook", type=Path, nargs="*", default=[], help="notebook .ipynb đã chạy, nơi tạo ra các hình")
    p.add_argument("--own-figures", type=Path, nargs="*", default=[], help="ảnh, thư mục hoặc tệp Word có hình của người dùng; các hình này không bị chấm cách vẽ")
    p.add_argument("--profile", default="office/general", help="mẫu căn lề, thụt dòng; mặc định %(default)s")
    p.add_argument("--rules", type=Path, help="tệp evaluation riêng; mặc định tìm evaluation.json gần tài liệu")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        k = cham(a.tep, a.notebook, a.profile, a.rules, a.own_figures)
    except (LoiTep, OSError, ValueError) as e:
        sys.exit(f"Lỗi: {e}")
    if a.json:
        print(json.dumps(k, ensure_ascii=False, indent=2))
    else:
        print(f"Điểm trình bày: {k['diem']}/100, {'ĐẠT' if k['dat'] else 'CHƯA ĐẠT'} (cần {k['muc_dat']} và không còn mục CAO)")
        if k["evaluation"]:
            print(f"Theo evaluation riêng {k['evaluation']['tep']}: {'; '.join(k['evaluation']['doi']) or 'chưa đổi gì'}")
        for x in k["loi"]:
            print(f"\n-{x['tru']}  [{x['muc']}] {x['ten']}: {x['so']} chỗ\n    Sửa: {x['sua']}")
            print("\n".join(f"    · {v}" for v in x["vi_du"][:6]))
    sys.exit(1 if a.strict and not k["dat"] else 0)


if __name__ == "__main__":
    main()
