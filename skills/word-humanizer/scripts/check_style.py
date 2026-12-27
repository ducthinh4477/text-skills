#!/usr/bin/env python3
"""Chấm trình bày .docx theo luật: chữ đen trắng, bảng Table Grid, hình từ notebook, ít ngoặc tròn. Trừ điểm từ 100.

  python3 check_style.py out.docx --notebook output/figures.ipynb
  python3 check_style.py out.docx --strict        # mã thoát 1 nếu còn lỗi CAO hoặc dưới mức đạt

Mức trừ nằm ở quy_uoc.trinh_bay trong data/behavior-and-structure.json. Hình trên bìa (trước đề mục cấp 1 đầu tiên)
không bị xét, vì thường là logo. Script không đọc được chữ trong ảnh: hình không từ notebook thì phải xem bằng mắt.
"""
import argparse
import base64
import colorsys
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

from check_text import DU_LIEU, ngoac
from docx_reader import Doan, Docx, LoiTep, bat, gia_tri, w

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PHAN_CHU = r"word/(?:document|header\d*|footer\d*|footnotes|endnotes)\.xml"
NHAN_DAI = 40  # nhãn trục, tên khối dài hơn mức này là lời giải thích
VE_CHU = (r"plt\.title\s*\(|\.set_title\s*\(|\.suptitle\s*\(|\.figtext\s*\(|\.annotate\s*\((?!\s*(?:\"\"|'')\s*,)|[(,]\s*title\s*=(?!=)"
          r"|\.(?:text|set_[xy]label|[xy]label)\s*\([^\n]*?(?:\"[^\"\n]{%d,}\"|'[^'\n]{%d,}')" % (NHAN_DAI, NHAN_DAI))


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


def la_nghieng_nho(x, r, co):
    # "Nơi nhận" in nghiêng cỡ 12 là đúng Nghị định 30/2020/NĐ-CP.
    return bool(co and x.chu_cua(r).strip() and bat(x.rp(r, "i")) and (x.co_chu(r) or co) < co and not x.chu.strip().startswith("Nơi nhận"))


def ma_luoi(d):
    return next((m for m, k in d._kieu.items() if (k["ten"] or "").lower() == "table grid"), None)


def la_bo_cuc(t, o_bia=False):
    """Khung sắp chữ, không phải bảng số liệu: không viền và tối đa 3 hàng (chữ ký, quốc hiệu, công thức). Trên bìa thì chỉ cần một trong hai."""
    vien = [c for ten in ("tblBorders", "tcBorders") for b in t.iter(w(ten)) for c in b]
    co_kieu = gia_tri(t.find(f"{w('tblPr')}/{w('tblStyle')}")) not in (None, "TableNormal")
    ngan, tron = len(t.findall(w("tr"))) <= 3, not co_kieu and all(gia_tri(c) in ("nil", "none") for c in vien)
    return ngan or tron if o_bia else ngan and tron


def bang_lech(d, t):
    """Lý do bảng không phải Table Grid trơn, hoặc None."""
    if gia_tri(t.find(f"{w('tblPr')}/{w('tblStyle')}")) != (ma_luoi(d) or "?"):
        return "không dùng kiểu Table Grid"
    if t.find(f"{w('tblPr')}/{w('tblBorders')}") is not None or next(t.iter(w("tcBorders")), None) is not None:
        return "viền đặt riêng"
    if any((s.get(w("fill")) or "auto").upper() not in ("AUTO", "FFFFFF") for s in t.iter(w("shd"))):
        return "có tô nền"
    return None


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


def mau_anh(b):
    """'xanh', 'mau', None (đen trắng xám) hoặc '?' nếu không đọc được. Bỏ qua nhiễu dưới 0,03% số điểm."""
    d = diem_anh(b)
    if d is None:
        return "?"
    dem = Counter()
    for (r, g, x), k in d.items():
        dem[loai_mau(r, g, x) if max(r, g, x) - min(r, g, x) >= 40 else None] += k
    nguong = 0.0003 * sum(d.values())
    return "xanh" if dem["xanh"] > nguong else "mau" if dem["mau"] > nguong else None


def doc_notebook(tep):
    """(mã băm các ảnh PNG do notebook in ra, các dòng mã vẽ chữ trong hình)."""
    anh, chu = set(), []
    for f in tep:
        nb = json.loads(Path(f).read_text(encoding="utf-8"))
        for o in nb.get("cells", []):
            if o.get("cell_type") != "code":
                continue
            ma = "".join(o.get("source", []))
            chu += [f"{Path(f).name}: {m[0].strip()[:60]}" for m in re.finditer(VE_CHU, re.sub(r"legend\([^()]*\)|#[^\n]*", "", ma))]
            for r in o.get("outputs", []):
                if png := r.get("data", {}).get("image/png"):
                    anh.add(hashlib.sha256(base64.b64decode("".join(png))).hexdigest())
    return anh, chu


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


def soat_trinh_bay(tep, notebook=()):
    """{mã lỗi: [ví dụ]} theo quy_uoc.trinh_bay, và số ảnh chưa kiểm được màu."""
    luat = json.loads(DU_LIEU.read_text(encoding="utf-8"))["quy_uoc"]["trinh_bay"]
    d, loi, mu = Docx(tep), {k: [] for k in luat["loi"]}, 0
    try:
        co = co_than(d)
        for n, doan in cac_phan(d):
            noi = "" if n == "word/document.xml" else f"{Path(n).stem}, "
            for x in doan:
                co_chu = [r for r in x.run if x.chu_cua(r).strip()]
                for m in {m for r in co_chu if (m := mau_chu(d, x, r)).lower() not in ("auto", "000000")}:
                    loi["chu_xanh" if loai_hex(m) == "xanh" else "chu_mau"].append(f"{noi}đoạn {x.so} màu {m}: {x.chu.strip()[:40]}")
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
            if not la_bo_cuc(t, so.get(dau, 0) < bia) and (vi := bang_lech(d, t)):
                loi["bang_khac_luoi"].append(f"bảng thứ {i}: {vi}")
        anh, chu = doc_notebook(notebook)
        loi["chu_trong_hinh"] = chu
        for i, (x, ten) in enumerate(cac_hinh(d), 1):
            nhan = f"hình thứ {i} ({Path(ten).name})"
            if thieu_loi(d, x):
                loi["hinh_thieu_loi"].append(nhan)
            b = d.chu("word/" + ten) or b""
            if ten.startswith("charts/"):
                loi["hinh_ngoai_notebook"].append(nhan + ", biểu đồ của Word")
                if re.search(rb'schemeClr val="(?:accent|tx2|dk2|hlink)', b) or b"schemeClr" not in b and b"srgbClr" not in b:
                    loi["hinh_xanh"].append(nhan + ", dùng màu chủ đề")
                continue
            if hashlib.sha256(b).hexdigest() not in anh:
                loi["hinh_ngoai_notebook"].append(nhan)
            m = mau_anh(b)
            mu += m == "?"
            if m in ("xanh", "mau"):
                loi["hinh_xanh" if m == "xanh" else "hinh_mau"].append(nhan)
        k = ngoac([(x.so, x.chu) for x in d.doan if x.chu.strip()], luat["ngoac"])
        loi["ngoac_day"] = [f"đoạn {i}: {n} cặp" for i, n in k["doan_day"]] + [f"{len(c)} đoạn liền nhau đều có ngoặc, từ đoạn {c[0]}" for c in k["lien_tiep"]]
        if k["vuot"]:
            loi["ngoac_day"].append(f"cả bài {k['so_cap']} cặp, {k['tren_1000']}/1.000 chữ (mức {luat['ngoac']['tren_1000']})")
    finally:
        d.zip.close()
    return {k: v for k, v in loi.items() if v}, mu, luat


def cham(tep, notebook=()):
    loi, mu, luat = soat_trinh_bay(tep, notebook)
    muc = [dict(ma=k, **{a: luat["loi"][k][a] for a in ("ten", "muc", "sua")}, so=len(v), vi_du=v,
                tru=min(luat["loi"][k]["tru"] * len(v), luat["loi"][k]["toi_da"])) for k, v in loi.items()]
    muc.sort(key=lambda x: (x["muc"] != "CAO", -x["tru"]))
    diem = max(0, 100 - sum(x["tru"] for x in muc))
    return dict(diem=diem, dat=diem >= luat["diem_dat"] and not any(x["muc"] == "CAO" for x in muc), muc_dat=luat["diem_dat"], loi=muc, anh_chua_kiem_mau=mu)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep", type=Path)
    p.add_argument("--notebook", type=Path, nargs="*", default=[], help="notebook .ipynb đã chạy, nơi tạo ra các hình")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        k = cham(a.tep, a.notebook)
    except (LoiTep, OSError, ValueError) as e:
        sys.exit(f"Lỗi: {e}")
    if a.json:
        print(json.dumps(k, ensure_ascii=False, indent=2))
    else:
        print(f"Điểm trình bày: {k['diem']}/100, {'ĐẠT' if k['dat'] else 'CHƯA ĐẠT'} (cần {k['muc_dat']} và không còn mục CAO)")
        for x in k["loi"]:
            print(f"\n-{x['tru']}  [{x['muc']}] {x['ten']}: {x['so']} chỗ\n    Sửa: {x['sua']}")
            print("\n".join(f"    · {v}" for v in x["vi_du"][:6]))
        if k["anh_chua_kiem_mau"]:
            print(f"\n{k['anh_chua_kiem_mau']} ảnh chưa kiểm được màu. Cài pymupdf hoặc pillow, hoặc mở từng ảnh xem.")
    sys.exit(1 if a.strict and not k["dat"] else 0)


if __name__ == "__main__":
    main()
