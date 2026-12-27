#!/usr/bin/env python3
"""Dọn rác định dạng trong .docx và ghi ra tệp mới. Không đụng vào câu chữ, hình, bảng.

  python3 clean_docx.py essay.docx -o clean.docx                    # xóa ký tự rộng bằng không
  python3 clean_docx.py essay.docx -o clean.docx --dash-bullets    # chấm tròn thành - (cấp 1) và + (cấp 2)
  python3 clean_docx.py essay.docx -o clean.docx --remove-shading --nbsp    # bỏ nền chữ, đổi U+00A0 thành khoảng trắng

Script không sửa siêu dữ liệu, thời gian chỉnh sửa hay rsid. Các mục đó phải phản ánh đúng quá trình làm bài.
"""
import argparse
import re
import sys
import zipfile
from pathlib import Path

from docx_reader import Docx, LoiTep

# U+200C, U+200D có nghĩa trong emoji và một số chữ viết nên chỉ báo ở inspect_docx.py, không tự xóa.
RONG = "\u200b\u2060\ufeff"
PHAN_CHU = re.compile(r"word/(?:document|header\d*|footer\d*|footnotes|endnotes)\.xml")


def don_chu(x, nbsp):
    dem = 0

    def mot(m):
        nonlocal dem
        c = re.sub(r"&#x([0-9A-Fa-f]+);|&#(\d+);",
                   lambda e: chr(int(e[1], 16) if e[1] else int(e[2]))
                   if (int(e[1], 16) if e[1] else int(e[2])) in (0x200B, 0x2060, 0xFEFF, 0xA0) else e[0], m[2])
        moi = re.sub(f"[{RONG}]", "", c)
        dem += len(c) - len(moi)
        if nbsp:
            dem += moi.count("\u00a0")
            moi = moi.replace("\u00a0", " ")
        if moi == c:
            return m[0]
        mo = m[1]
        if moi != moi.strip() and "xml:space" not in mo:
            mo = mo[:-1] + ' xml:space="preserve">'
        return mo + moi + "</w:t>"

    return re.sub(r"(<w:t(?: [^>]*)?(?<!/)>)([^<]*)</w:t>", mot, x), dem


def bo_nen(x):
    """Chỉ bỏ nền ở mức run (w:rPr), không đụng nền ô bảng hay nền đoạn."""
    dem = 0

    def mot(m):
        nonlocal dem
        moi, n = re.subn(r"<w:shd [^>]*/>", "", m[0])
        dem += n
        return moi

    x = re.sub(r"<w:r(?: [^>]*)?><w:rPr>.*?</w:rPr>", mot, x, flags=re.S)
    return x, dem


def gach(x):
    dem = 0

    def cap(m):
        nonlocal dem
        c = m[0]
        if 'w:numFmt w:val="bullet"' not in c:
            return c
        so = int(re.search(r'w:ilvl="(\d+)"', c)[1])
        moi = re.sub(r"<w:lvlText [^>]*/>", f'<w:lvlText w:val="{"-" if so % 2 == 0 else "+"}"/>', c)
        moi = re.sub(r"<w:lvlPicBulletId [^>]*/>", "", moi)
        phong = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:hint="default"/>'
        if re.search(r"<w:rFonts [^>]*/>", moi):
            moi = re.sub(r"<w:rFonts [^>]*/>", phong, moi)
        elif "<w:rPr>" in moi:
            moi = moi.replace("<w:rPr>", "<w:rPr>" + phong)
        else:
            moi = moi.replace("</w:lvl>", f"<w:rPr>{phong}</w:rPr></w:lvl>")
        dem += moi != c
        return moi

    return re.sub(r"<w:lvl .*?</w:lvl>", cap, x, flags=re.S), dem


def don(vao, ra, nbsp=False, nen=False, gach_dau_dong=False):
    Docx(vao)  # kiểm tra tệp đọc được trước khi ghi
    dem = dict(ky_tu=0, nen=0, cap_danh_sach=0)
    tam = Path(str(ra) + ".tam")
    try:
        with zipfile.ZipFile(vao) as z, zipfile.ZipFile(tam, "w", zipfile.ZIP_DEFLATED) as o:
            for m in z.infolist():
                b = z.read(m.filename)
                if PHAN_CHU.fullmatch(m.filename):
                    x = b.decode("utf-8")
                    y, n = don_chu(x, nbsp)
                    dem["ky_tu"] += n
                    if nen:
                        y, n = bo_nen(y)
                        dem["nen"] += n
                    b = y.encode("utf-8") if y != x else b
                elif gach_dau_dong and m.filename == "word/numbering.xml":
                    y, dem["cap_danh_sach"] = gach(b.decode("utf-8"))
                    b = y.encode("utf-8")
                o.writestr(zipfile.ZipInfo(m.filename, m.date_time), b, compress_type=m.compress_type)
        Docx(tam)  # tệp mới phải đọc lại được
        tam.replace(ra)
    finally:
        tam.unlink(missing_ok=True)
    return dem


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep", type=Path)
    p.add_argument("-o", "--output", type=Path, required=True)
    p.add_argument("--nbsp", action="store_true", help="đổi khoảng trắng không ngắt thành khoảng trắng thường")
    p.add_argument("--remove-shading", action="store_true", help="bỏ màu nền chữ còn sót khi dán từ web")
    p.add_argument("--dash-bullets", action="store_true", help="đổi chấm tròn đầu dòng thành - và +")
    p.add_argument("--overwrite", action="store_true", help="cho phép ghi đè tệp kết quả đã có")
    a = p.parse_args()
    if a.output.resolve() == a.tep.resolve():
        sys.exit("Lỗi: tệp kết quả phải khác tệp gốc")
    if a.output.exists() and not a.overwrite:
        sys.exit(f"Lỗi: {a.output} đã có; thêm --overwrite nếu muốn thay")
    try:
        k = don(a.tep, a.output, a.nbsp, a.remove_shading, a.dash_bullets)
    except (LoiTep, OSError) as e:
        sys.exit(f"Lỗi: {e}")
    print(f"Đã ghi {a.output}: {k['ky_tu']} ký tự, {k['nen']} chỗ tô nền, {k['cap_danh_sach']} cấp danh sách")


if __name__ == "__main__":
    main()
