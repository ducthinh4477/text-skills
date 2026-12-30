#!/usr/bin/env python3
"""Đọc cấu trúc bên trong .docx: thông tin tệp, run/rsid, định dạng lạ, ký tự ẩn, quy cách trình bày.

  python3 inspect_docx.py essay.docx
  python3 inspect_docx.py essay.docx --profile office/general

Chỉ đọc, không sửa tệp. Không dấu vết nào ở đây chứng minh được ai viết bài.
"""
import argparse
import json
import math
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

from docx_reader import Docx, LoiTep, bat, gia_tri, w

MAU = Path(__file__).resolve().parent.parent / "profiles"
AN = {"\u200b": "U+200B khoảng trắng rộng bằng không", "\u200c": "U+200C", "\u200d": "U+200D",
      "\u2060": "U+2060", "\ufeff": "U+FEFF", "\u00ad": "U+00AD gạch nối mềm", "\u00a0": "U+00A0 khoảng trắng không ngắt"}
DAU = {"\u2014": "gạch dài", "\u2013": "gạch vừa", "\u201c": "ngoặc cong", '"': "ngoặc thẳng"}
CONG_CU = r"python-docx|pandoc|aspose|docx4j|openpyxl|phpword|docx\.js|LibreOffice|Google"
CANH = {"both": "đều hai bên", "center": "giữa", "left": "trái", "right": "phải", "start": "trái", "end": "phải"}


def thong_tin(d):
    ra = {}
    app, core = d.xml("docProps/app.xml"), d.xml("docProps/core.xml")
    lay = {}
    for goc in (app, core):
        for x in (goc if goc is not None else []):
            lay[x.tag.split("}")[-1]] = (x.text or "").strip()
    for k in ("Application", "AppVersion", "TotalTime", "Words", "Pages", "revision", "created", "modified", "description"):
        if lay.get(k):
            ra[k] = lay[k]
    ra["co_ten_nguoi_tao"] = bool(lay.get("creator"))
    ra["co_ten_nguoi_sua"] = bool(lay.get("lastModifiedBy"))
    ra["cong_cu"] = sorted(set(m[0] for k in ("Application", "description", "creator", "Template")
                               for m in re.finditer(CONG_CU, lay.get(k, ""), re.I)))
    return ra


def phan_cau_truc(d):
    dai = [x for x in d.doan if len(x.chu.split()) >= 20]
    run = [sum(bool(x.chu_cua(r)) for r in x.run) for x in dai]
    cai = d.xml("word/settings.xml")
    rs = cai.find(w("rsids")) if cai is not None else None
    dung = {v for e in d.than.iter() for k, v in e.attrib.items() if k.startswith(w("rsid"))}
    phong, nen, web = Counter(), [], []
    for x in d.doan:
        for r in x.run:
            c = len(x.chu_cua(r).strip())
            if c:
                phong[x.phong(r) or "(theo chủ đề)"] += c
                g = r.find(f"{w('rPr')}/{w('shd')}")
                if g is not None and gia_tri(g, "fill", "auto").lower() not in ("auto", "ffffff") and not x.trong_bang:
                    nen.append(x.so)
        if x.chuoi and "normal (web)" in (x.chuoi[0]["ten"] or "").lower():
            web.append(x.so)
    tong = sum(phong.values()) or 1
    return dict(doan_tu_20_chu=len(dai), run_moi_doan=st.median(run) if run else None,
                doan_mot_run=sum(n == 1 for n in run), rsid_trong_settings=0 if rs is None else len(rs.findall(w("rsid"))),
                rsid_dang_dung=len(dung), phong={k: round(100 * v / tong, 1) for k, v in phong.most_common(8)},
                run_co_nen=sorted(set(nen)), kieu_web=web,
                sua_doi_chua_duyet=sum(1 for _ in d.than.iter(w("ins"))) + sum(1 for _ in d.than.iter(w("del"))),
                chu_thich=len(list(d.xml("word/comments.xml") if "word/comments.xml" in d.ten else [])))


def ky_tu(d):
    an, dau, md = {}, Counter(), []
    for x in d.doan:
        for c, ten in AN.items():
            if c in x.chu:
                m = an.setdefault(ten, dict(so_lan=0, doan=[]))
                m["so_lan"] += x.chu.count(c)
                m["doan"].append(x.so)
        for c, ten in DAU.items():
            dau[ten] += x.chu.count(c)
        if re.search(r"\*\*[^*\s][^*]*\*\*|^#{1,6} |```", x.chu):
            md.append(x.so)
    ds = Counter()
    for x in d.doan:
        n = x.danh_sach()
        if n and n[2] == "bullet" and x.chu.strip():
            k = {"\uf0b7": "•", "\uf02d": "-", "\uf0a7": "▪"}.get(n[3], n[3].strip() or "(trống)")
            ds[f"U+{ord(k):04X}" if len(k) == 1 and "\ue000" <= k <= "\uf8ff" else k] += 1
    return dict(ky_tu_an=an, dau_cau=dict(dau), markdown=md, dau_dong=dict(ds))


TEN_LOAI = {"khung": "chữ trong bảng ẩn viền", "ten_bang": "tên bảng", "ten_hinh": "tên hình", "bang": "chữ trong bảng", "than_bai": "thân bài",
            "tai_lieu_tham_khao": "tài liệu tham khảo"}
TEN_LE = (("tren", "top", "trên"), ("duoi", "bottom", "dưới"), ("trai", "left", "trái"), ("phai", "right", "phải"))
DON_CACH = r"(?i)consolas|courier|mono|menlo|symbol|wingdings|cambria math"


def nap_mau(ten):
    """Đọc mẫu trình bày theo tên trong profiles/ (ví dụ office/general) hoặc theo đường dẫn tệp .json."""
    f = Path(ten)
    if f.suffix != ".json" or not f.exists():
        f = MAU / f"{ten}.json"
        if not f.resolve().is_relative_to(MAU.resolve()) or not f.exists():
            raise LoiTep(f"không có mẫu '{ten}'. Đang có: {', '.join(cac_mau())}")
    try:
        q = json.loads(f.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        raise LoiTep(f"mẫu {f} không đọc được: {e}") from e
    if not isinstance(q, dict) or not {"le", "phong"} <= set(q):
        raise LoiTep(f"mẫu {f} phải có ít nhất 'le' và 'phong'")
    return q


def cac_mau():
    return sorted(str(f.relative_to(MAU).with_suffix("").as_posix()) for f in MAU.rglob("*.json"))


def dich(v, y, sai=0.0):
    """None nếu v đã đạt, ngược lại là giá trị cần đổi thành. y là một số hoặc một khoảng [từ, đến]."""
    lo, hi = y if isinstance(y, list) else (y, y)
    return None if lo - sai <= v <= hi + sai else lo if v < lo else hi


def viet(y):
    return f"{y[0]:g}-{y[1]:g}" if isinstance(y, list) else f"{y:g}"


QUOC_HIEU = r"(?i)cộng ho[àa] xã hội chủ nghĩa|cộng hòa xã hội chủ nghĩa|đảng cộng sản việt nam"
CHU_KY = r"(?i)\(\s*ký\b[^)]*\)|\bký[ ,]+(?:và )?(?:ghi )?rõ họ tên"
RONG_CHU = 0.44  # bề rộng trung bình của một ký tự so với cỡ chữ, đo trên Times New Roman


def _hien(n):
    return n is not None and gia_tri(n) not in ("nil", "none")


def _vien_kieu(d, ma):
    """{cạnh: có hiện viền không} do kiểu bảng quy định."""
    if not hasattr(d, "_vien"):
        s = d.xml("word/styles.xml")
        d._vien = {k.get(w("styleId")): k for k in s.iter(w("style")) if k.get(w("type")) == "table"} if s is not None else {}
    ra, qua = {}, []
    while ma in d._vien and ma not in qua:
        qua.append(ma)
        for ten in ("tblBorders", "tcBorders"):
            for b in d._vien[ma].iter(w(ten)):
                for c in b:
                    ra.setdefault(c.tag, _hien(c))
        ma = gia_tri(d._vien[ma].find(w("basedOn")))
    return ra


def vien_hien(d, t):
    """Bảng còn cạnh nào nhìn thấy không. Viền đặt ở ô thắng viền của bảng, viền của bảng thắng viền của kiểu."""
    ma = gia_tri(t.find(f"{w('tblPr')}/{w('tblStyle')}"))
    chung = _vien_kieu(d, ma)
    if ma not in (None, "TableNormal") and ma not in d._vien:
        chung = {w(c): True for c in ("top", "left", "bottom", "right")}  # kiểu không có trong tệp: coi như có viền, để khỏi bỏ sót bảng số liệu
    rieng = t.find(f"{w('tblPr')}/{w('tblBorders')}")
    chung.update({c.tag: _hien(c) for c in (rieng if rieng is not None else [])})
    for o in t.iter(w("tc")):
        b = o.find(f"{w('tcPr')}/{w('tcBorders')}")
        for canh, trong in (("top", "insideH"), ("bottom", "insideH"), ("left", "insideV"), ("right", "insideV")):
            n = b.find(w(canh)) if b is not None else None
            if _hien(n) if n is not None else chung.get(w(canh)) or chung.get(w(trong)):
                return True
    return False


def an_co_y(t):
    """Viền bị tắt hẳn (No Border), khác với bảng chưa ai đặt viền."""
    b = t.find(f"{w('tblPr')}/{w('tblBorders')}")
    o = [x.find(f"{w('tcPr')}/{w('tcBorders')}") for x in t.iter(w("tc"))]
    return (b is not None and len(b) >= 4 and not any(map(_hien, b))) or (bool(o) and all(x is not None and len(x) and not any(map(_hien, x)) for x in o))


def doan_cua(d, nut):
    """Các đoạn văn nằm trong một bảng, một ô, hoặc chính đoạn đó."""
    if not hasattr(d, "_x_cua"):
        d._x_cua = {x.p: x for x in d.doan}
    return [d._x_cua[p] for p in nut.iter(w("p")) if p in d._x_cua]


def toan_dam(d, nut):
    r = [(x, z) for x in doan_cua(d, nut) for z in x.run if x.chu_cua(z).strip()]
    return bool(r) and all(bat(x.rp(z, "b")) for x, z in r)


def co_hang_dau(d, t):
    """Hàng đầu là tiêu đề cột. Bảng "nhãn: giá trị" có cột đầu in đậm từ trên xuống thì không tính."""
    hang = t.findall(w("tr"))
    if len(hang) < 2:
        return False
    co_chu = lambda n: any(x.chu.strip() for x in doan_cua(d, n))
    lap = hang[0].find(f"{w('trPr')}/{w('tblHeader')}") is not None
    dau_cot = [h.find(w("tc")) for h in hang[1:]]
    return (lap or all(toan_dam(d, o) for o in hang[0].findall(w("tc")) if co_chu(o))) and not all(o is not None and toan_dam(d, o) for o in dau_cot)


def co_ten_bang(d, t):
    """Ngay trên bảng có dòng "Bảng 2.1. ..."."""
    con = list(d.than)
    if t not in con:
        return False
    for n in reversed(con[:con.index(t)]):
        chu = "".join(x.chu for x in doan_cua(d, n)).strip()
        if chu or n.tag == w("tbl"):
            return n.tag == w("p") and bool(re.match(r"Bảng\s+[A-Z\d]", chu))
    return False


def la_khung_ten(d, t):
    """Bảng chứa quốc hiệu hoặc chỗ ký tên."""
    chu = "\n".join(x.chu for x in doan_cua(d, t))
    return bool(re.search(QUOC_HIEU, chu) or re.search(CHU_KY, chu))


def la_bo_cuc(d, t, o_bia=False):
    """Bảng dùng để xếp chữ cạnh nhau rồi ẩn viền: quốc hiệu, chữ ký, logo và tên, cột nhãn và nội dung. Không phải bảng số liệu.

    Trên bìa thì chỉ cần ngắn hoặc ẩn viền. Trong thân bài phải ẩn viền, không có dòng "Bảng 2.1" ở trên, và hoặc ngắn,
    hoặc người viết đã chủ động tắt viền mà không có hàng tiêu đề cột.
    """
    ngan, an = len(t.findall(w("tr"))) <= 3, not vien_hien(d, t)
    if o_bia:
        return ngan or an
    if not an or co_ten_bang(d, t):
        return False
    if an_co_y(t):
        return ngan or not co_hang_dau(d, t)
    return ngan and (la_khung_ten(d, t) or not co_hang_dau(d, t))


def khung_hien(d, t):
    """Bảng quốc hiệu hoặc chữ ký mà vẫn còn hiện viền."""
    return len(t.findall(w("tr"))) <= 3 and la_khung_ten(d, t) and not co_hang_dau(d, t) and vien_hien(d, t)


def rong_trang(d):
    """Bề rộng vùng chữ của trang, tính bằng twip."""
    for s in d.than.iter(w("sectPr")):
        kho, le = s.find(w("pgSz")), s.find(w("pgMar"))
        if kho is not None and le is not None:
            return int(kho.get(w("w"), "11906")) - int(le.get(w("left"), "1417")) - int(le.get(w("right"), "1134"))
    return 9355


def uoc_dong(x, rong):
    """Số dòng ước lượng của một đoạn trong bề rộng tính bằng twip."""
    co = max((x.co_chu(r) or 0 for r in x.run if x.chu_cua(r).strip()), default=0) or 12
    return sum(max(1, math.ceil(len(c) * co * 20 * RONG_CHU / max(rong, 200))) for c in x.chu.strip().split("\n"))


DAU_DUNG = "-–+"  # dấu đầu dòng được dùng; \uf02d là dấu gạch trong phông Symbol
O_DANH_DAU = "☐☑☒□❑❏\uf0a8\uf06f\uf071\uf0fe\uf052"  # ô để tích trong biểu mẫu, không phải dấu đầu dòng
GO_TAY = re.compile(r"^(\s*)([•●⚫∙·‣▪■◾◆♦➢➤►▶❖\uf0b7\uf0a7\uf0d8]|[○◦])(\s*)(?=\S)")


def dau_cam(dau):
    """Dấu đầu dòng tự động không phải -, +: chấm tròn, ô vuông, mũi tên, hình."""
    return (dau or "").strip() not in ("", *DAU_DUNG, "\uf02d", *O_DANH_DAU)


def doi_dau_go_tay(chu):
    """Đoạn mở đầu bằng chấm tròn gõ tay thì đổi thành "- ", chấm rỗng thành "+ ". Đoạn khác giữ nguyên."""
    m = GO_TAY.match(chu)
    if not m:
        return chu
    return m[1] + ("+" if m[2] in "○◦" else "-") + (m[3] or " ") + chu[m.end():]


def co_dau_cam(x):
    n = x.danh_sach()
    return bool(x.chu.strip()) and (n is not None and n[2] == "bullet" and dau_cam(n[3]) or doi_dau_go_tay(x.chu) != x.chu)


def la_y(x):
    """Ý trong danh sách, kể cả dấu gạch gõ tay."""
    return bool(x.danh_sach() or re.match(r"[-–+]\s", doi_dau_go_tay(x.chu.strip())))


def la_cau_dan(d, x, q):
    """Câu ngắn một dòng, kết bằng dấu hai chấm, ngay dưới là danh sách lùi vào ít hơn mức thụt đầu dòng."""
    thut, ds = q.get("than_bai", {}).get("thut"), q.get("danh_sach") or {}
    if "cau_dan" not in ds or not thut or not x.chu.strip().endswith(":") or uoc_dong(x, rong_trang(d)) > 1:
        return False
    sau = next((y for y in d.doan[x.so + 1:] if y.chu.strip() or co_hinh(y)), None)
    if sau is None or sau.trong_bang or not la_y(sau):
        return False
    return max(sum(sau.thut()), 567 * ds["dau"]) < 567 * (thut[0] if isinstance(thut, list) else thut) - 60


def phan_loai(d):
    """(đoạn, loại, cấp đề mục, run dài nhất) cho từng đoạn có chữ. Bỏ qua bìa: chỉ tính từ đề mục cấp 1 đầu tiên."""
    tham_khao = False
    khung = {p for t in d.than.iter(w("tbl")) if la_bo_cuc(d, t) or khung_hien(d, t) for p in t.iter(w("p"))}
    bat_dau = next((x.so for x in d.doan if x.cap_de_muc() == 1 and x.chu.strip()), 0)
    for x in d.doan:
        r = max(x.run, key=lambda r: len(x.chu_cua(r)), default=None)
        t = x.chu.strip()
        if x.so < bat_dau or r is None or not t:
            continue
        cap = x.cap_de_muc()
        if cap or re.fullmatch(r"(?i)(danh mục )?tài liệu tham khảo|references", t):
            tham_khao = bool(re.search(r"(?i)tài liệu tham khảo|references", t))
            if tham_khao and not cap:
                yield x, "ten_tham_khao", 0, r
                continue
        ngan = len(t.split()) <= 40
        loai = "de_muc" if cap else "ten_bang" if ngan and re.match(r"Bảng (?:[A-Z]\.)?\d+(?:\.\d+)*\s*[.:]\s", t) else \
            "ten_hinh" if ngan and re.match(r"Hình (?:[A-Z]\.)?\d+(?:\.\d+)*\s*[.:]\s", t) else \
            "khung" if x.p in khung else "tai_lieu_tham_khao" if tham_khao else "bang" if x.trong_bang else "than_bai"
        yield x, loai, cap, r


def co_hinh(x):
    """Đoạn chỉ chứa hình đặt cùng dòng chữ, không phải hình trôi."""
    return not x.chu.strip() and any(n.tag.endswith(("}inline", "}pict", "}blip")) for n in x.p.iter()) and not any(n.tag.endswith("}anchor") for n in x.p.iter())


def lech_doan(d, q):
    """(mã, đoạn, lùi trái, lùi dòng đầu) của đoạn cần chỉnh thụt lề; hình chưa căn giữa có mã "hinh"."""
    thut, ds = q.get("than_bai", {}).get("thut"), q.get("danh_sach")
    dau_bai = next((x.so for x in d.doan if x.cap_de_muc() == 1 and x.chu.strip()), 0)
    for x in d.doan:
        if x.so >= dau_bai and not x.trong_bang and co_hinh(x) and (gia_tri(x.pp("jc")) != "center" or any(x.thut())):
            yield "hinh", x, 0, 0
    for x, loai, cap, r in phan_loai(d):
        trai, dau = x.thut()
        canh, kieu = gia_tri(x.pp("jc"), mac_dinh="left"), (x.chuoi[0]["ten"] or "").lower() if x.chuoi else ""
        if loai in ("ten_bang", "ten_hinh") and canh == "center" and (trai or dau):
            yield "ten", x, 0, 0
        if loai != "than_bai" or x.trong_bang:
            continue
        if n := x.danh_sach():
            bac = max(n[1], int(m[1]) - 1 if (m := re.search(r"list (?:bullet|number) (\d)$", kieu)) else 0)
            if ds and trai + dau < 567 * (ds["dau"] + ds["chu"] * bac) - 170:
                yield "danh_sach", x, round(567 * ds["chu"] * (bac + 1)), -round(567 * (ds["chu"] - ds["dau"]))
        elif ds and (m := re.match(r"([-–+])\s", doi_dau_go_tay(x.chu.strip()))) and canh not in ("center", "right", "end"):
            vi_tri = ds["chu"] if m[1] == "+" else ds["dau"]  # dấu gõ tay đứng thẳng hàng với dấu của danh sách tự động
            if trai + dau < 567 * vi_tri - 60:
                treo = 0.34 if m[1] == "+" else 0.25
                yield "danh_sach", x, round(567 * (vi_tri + treo)), -round(567 * treo)
        elif la_cau_dan(d, x, q):
            if canh not in ("center", "right", "end") and not trai and abs(dau / 567 - ds["cau_dan"]) > 0.06:
                yield "cau_dan", x, 0, round(567 * ds["cau_dan"])
        elif thut and canh not in ("center", "right", "end") and not trai and not kieu.startswith("toc") and not re.search(r"\t\s*\d+$|^[-+•]\s", x.chu.strip()) \
                and not re.search(DON_CACH, x.phong(r) or "") and dich(dau / 567, thut, 0.06) is not None:
            yield "thut", x, 0, round(567 * dich(dau / 567, thut, 0.06))


TEN_THUT = {"thut": "đoạn văn chưa thụt đầu dòng đúng mẫu", "danh_sach": "danh sách sát lề trái", "cau_dan": "câu dẫn một dòng lùi sâu hơn dấu đầu dòng bên dưới", "hinh": "hình chưa căn giữa", "ten": "tên hình, tên bảng bị thụt nên lệch giữa"}


def quy_cach(d, q):
    loi = []
    for i, s in enumerate(d.than.iter(w("sectPr")), 1):
        le, kho = s.find(w("pgMar")), s.find(w("pgSz"))
        if kho is not None and abs(min(int(kho.get(w("w"))), int(kho.get(w("h")))) - 11906) > 30:
            loi.append(f"phần {i}: khổ giấy không phải A4")
        if le is not None:
            for ten, ma, nhan in TEN_LE:
                v = round(int(le.get(w(ma), "0")) / 567, 2)
                if dich(v, q["le"][ten], 0.06) is not None:
                    loi.append(f"phần {i}: lề {nhan} {v} cm, quy định {viet(q['le'][ten])} cm")
    gom = {}

    def them(mo_ta, x):
        gom.setdefault(mo_ta, []).append(x.so)

    for x, loai, cap, r in phan_loai(d):
        ph, t = x.phong(r), x.chu.strip()
        if ph and ph != q["phong"] and not re.search(DON_CACH, ph):
            them(f"phông {ph}, quy định {q['phong']}", x)
        y = q.get("de_muc", {}).get(str(cap)) if cap else q.get(loai)
        if not y:
            continue
        nhan = f"đề mục cấp {cap}" if cap else TEN_LOAI[loai]
        co, canh = x.co_chu(r), gia_tri(x.pp("jc"), mac_dinh="left")
        if "co" in y and co and dich(co, y["co"]) is not None:
            them(f"{nhan} cỡ {co:g}, quy định {viet(y['co'])}", x)
        for k, the, chu in (("dam", "b", "in đậm"), ("nghieng", "i", "in nghiêng")):
            co_chu = [z for z in x.run if x.chu_cua(z).strip()]
            if y.get(k) and not all(bat(x.rp(z, the)) for z in co_chu):
                them(f"{nhan} chưa {chu}", x)
            elif y.get(k) is False and any(bat(x.rp(z, the)) for z in co_chu):
                them(f"{nhan} đang {chu}, quy định không {chu}", x)
        if y.get("hoa") and t != t.upper() and not bat(x.rp(r, "caps")):
            them(f"{nhan} chưa in hoa", x)
        if "can" in y and {"start": "left", "end": "right"}.get(canh, canh) != y["can"] and (loai != "than_bai" or len(t) > 60):
            them(f"{nhan} căn {CANH.get(canh, canh)}, quy định căn {CANH[y['can']]}", x)
        if loai == "than_bai" and len(t) > 60 and "gian_dong" in q and x.gian_dong() is not None and dich(x.gian_dong(), q["gian_dong"]) is not None:
            them(f"giãn dòng {x.gian_dong()}, quy định {viet(q['gian_dong'])}", x)
    for ma, x, *_ in lech_doan(d, q):
        them(TEN_THUT[ma], x)
    loi += [f"{k}: {len(v)} đoạn (số {', '.join(map(str, v[:6]))}{'...' if len(v) > 6 else ''})"
            for k, v in sorted(gom.items(), key=lambda kv: -len(kv[1]))]
    return loi


def in_ra(k, q):
    t = k["thong_tin"]
    print("THÔNG TIN TỆP")
    for a, b in (("Application", "phần mềm"), ("TotalTime", "phút mở để sửa"), ("revision", "số lần lưu"), ("Words", "số chữ Word đếm"),
                 ("created", "tạo lúc"), ("modified", "sửa lúc"), ("description", "mô tả")):
        if a in t:
            print(f"  {b}: {t[a]}")
    if t["cong_cu"]:
        print(f"  có dấu công cụ: {', '.join(t['cong_cu'])}")
    print(f"  tên người tạo: {'có' if t['co_ten_nguoi_tao'] else 'không'}; tên người sửa cuối: {'có' if t['co_ten_nguoi_sua'] else 'không'}")
    c = k["cau_truc"]
    print("\nCẤU TRÚC")
    print(f"  đoạn từ 20 chữ: {c['doan_tu_20_chu']}, trong đó {c['doan_mot_run']} đoạn chỉ có một run; trung vị {c['run_moi_doan']} run mỗi đoạn")
    print(f"  mã rsid: {c['rsid_trong_settings']} trong settings, {c['rsid_dang_dung']} đang dùng")
    print("  phông theo số chữ: " + ", ".join(f"{a} {b}%" for a, b in c["phong"].items()))
    for a, b in (("run_co_nen", "đoạn có chữ tô nền"), ("kieu_web", "đoạn dùng kiểu Normal (Web)")):
        if c[a]:
            print(f"  {b}: {', '.join(map(str, c[a][:12]))}")
    if c["sua_doi_chua_duyet"] or c["chu_thich"]:
        print(f"  CÒN {c['sua_doi_chua_duyet']} chỗ theo dõi sửa đổi, {c['chu_thich']} chú thích: xử lý trước khi nộp")
    y = k["ky_tu"]
    print("\nKÝ TỰ")
    for a, b in y["ky_tu_an"].items():
        print(f"  {a}: {b['so_lan']} lần, đoạn {', '.join(map(str, b['doan'][:10]))}")
    print("  dấu câu: " + ", ".join(f"{a} {b}" for a, b in y["dau_cau"].items()))
    print("  dấu đầu dòng: " + (", ".join(f"'{a}' {b}" for a, b in y["dau_dong"].items()) or "không có"))
    if y["markdown"]:
        print(f"  còn ký hiệu Markdown ở đoạn {', '.join(map(str, y['markdown'][:12]))}")
    if "quy_cach" in k:
        print(f"\nQUY CÁCH: {q['nguon']}")
        for x in k["quy_cach"] or ["không thấy chỗ lệch trong các mục máy kiểm được"]:
            print("  " + x)
    print("\nSố đoạn đếm từ 0. Không dấu vết nào ở trên chứng minh được ai viết bài.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep")
    p.add_argument("--profile", help="mẫu trình bày: tên trong profiles/ hoặc đường dẫn .json. Đang có: " + ", ".join(cac_mau()))
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        d = Docx(a.tep)
        k = dict(thong_tin=thong_tin(d), cau_truc=phan_cau_truc(d), ky_tu=ky_tu(d))
        q = nap_mau(a.profile) if a.profile else None
        if q:
            k["quy_cach"] = quy_cach(d, q)
    except LoiTep as e:
        sys.exit(f"Lỗi: {e}")
    print(json.dumps(k, ensure_ascii=False, indent=2)) if a.json else in_ra(k, q)


if __name__ == "__main__":
    main()
