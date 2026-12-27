#!/usr/bin/env python3
"""Đổi tệp văn phòng thành PDF rồi thành ảnh từng trang, để người và trợ lý AI xem bằng mắt trước khi giao.

  python3 render_pages.py report.docx -o pages/
  python3 render_pages.py report.pdf -o pages/ --pages 1-3,8      # PDF xuất từ Word là bản đúng nhất
  python3 render_pages.py slides.pptx -o pages/ --engine docker

Kết quả: <name>.pdf, page-001.png ..., contact-sheet-1.png (nhiều trang trên một ảnh) và danh sách trang nên xem kỹ.

Cần một trong các thứ sau để đổi ra PDF: LibreOffice, hoặc Docker (ảnh gotenberg/gotenberg:8, khoảng 1-2 GB, chỉ tự tải khi
thêm --pull). Cần `pip install pymupdf`; nếu không có thì dùng `pdftoppm`, khi đó không có ảnh ghép và phần nhận xét trang.
Tệp gốc chỉ được đọc. Mọi việc chạy trên máy này.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DUOI = {".docx", ".doc", ".odt", ".rtf", ".pptx", ".ppt", ".odp", ".xlsx", ".xls", ".ods"}
ANH_DOCKER = "gotenberg/gotenberg:8"
TIM = ("soffice", "libreoffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice",
       r"C:\Program Files\LibreOffice\program\soffice.exe", r"C:\Program Files (x86)\LibreOffice\program\soffice.exe")
MOT_ANH = 12  # số trang trên một ảnh ghép


class LoiDung(Exception):
    pass


def chay(lenh, cho=240):
    try:
        r = subprocess.run(lenh, capture_output=True, text=True, errors="replace", timeout=cho)
    except subprocess.TimeoutExpired as e:
        raise LoiDung(f"{Path(lenh[0]).name} chạy quá {cho} giây") from e
    except OSError as e:
        raise LoiDung(f"không chạy được {lenh[0]}: {e}") from e
    return r


def co_docker(tai):
    if not shutil.which("docker"):
        return False
    if chay(["docker", "image", "inspect", ANH_DOCKER], 30).returncode == 0:
        return True
    return tai and chay(["docker", "pull", ANH_DOCKER], 1800).returncode == 0


def ra_pdf(tep, dich, may="auto", tai=False):
    """Đổi `tep` thành `dich` (PDF). Trả về tên công cụ đã dùng."""
    lo = next((x for x in map(shutil.which, TIM) if x), None) if may != "docker" else None
    if not lo and (may == "libreoffice" or not co_docker(tai)):
        raise LoiDung("không có công cụ đổi sang PDF. Chọn một cách: cài LibreOffice; chạy lại với --pull để tải ảnh Docker; "
                      "hoặc xuất PDF từ Word rồi đưa tệp .pdf vào script này")
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        vao = t / f"in{tep.suffix.lower()}"
        shutil.copyfile(tep, vao)
        doi = ["--headless", "--convert-to", "pdf", "--outdir"]
        if lo:
            r = chay([lo, f"-env:UserInstallation={(t / 'lo').as_uri()}", *doi, str(t), str(vao)])
        else:
            ai = ["-u", f"{os.getuid()}:{os.getgid()}"] if hasattr(os, "getuid") else []
            r = chay(["docker", "run", "--rm", "--network", "none", *ai, "-e", "HOME=/tmp", "-v", f"{t}:/w", "--entrypoint", "soffice",
                      ANH_DOCKER, "-env:UserInstallation=file:///tmp/lo", *doi, "/w", f"/w/{vao.name}"])
        kq = t / "in.pdf"
        if not kq.exists():
            raise LoiDung(f"đổi sang PDF không thành công: {(r.stderr or r.stdout).strip()[-400:] or 'không rõ lý do'}")
        shutil.copyfile(kq, dich)
    return "LibreOffice" if lo else "LibreOffice trong Docker"


def doc_trang(chuoi, tong):
    if not chuoi:
        return list(range(1, tong + 1))
    ra = set()
    for x in chuoi.split(","):
        m = re.fullmatch(r"\s*(\d+)(?:-(\d+))?\s*", x)
        if not m:
            raise LoiDung(f"--pages không đọc được '{x}'. Ví dụ đúng: 1-3,8")
        ra |= set(range(int(m[1]), int(m[2] or m[1]) + 1))
    ra = sorted(i for i in ra if 1 <= i <= tong)
    if not ra:
        raise LoiDung(f"--pages nằm ngoài tài liệu ({tong} trang)")
    return ra


def nhan_xet(trang, so, tong):
    """Chỗ nên nhìn kỹ. Đây là gợi ý theo hình học của trang, không phải lỗi chắc chắn."""
    cao, ra = trang.rect.height, []
    khoi = [(b[1], b[3], b[4].strip()) for b in trang.get_text("blocks") if b[6] == 0 and b[4].strip()]
    anh = [i["bbox"] for i in trang.get_image_info()]
    # bỏ đầu trang, chân trang và số trang
    than = [k for k in khoi if cao * 0.06 < k[0] and k[1] < cao * 0.93 and not re.fullmatch(r"[\divxlc]+", k[2], re.I)]
    day = max([k[1] for k in than] + [a[3] for a in anh], default=0)
    if not than and not anh:
        ra.append("trang trống")
    elif so < tong and day < cao * 0.55:
        ra.append(f"trống khoảng {100 - round(100 * day / cao)}% phía dưới")
    if than and so < tong:
        cuoi = max(than)[2].split("\n")[-1].strip()
        if max(than)[1] >= day - 1 and len(cuoi) < 90 and re.match(r"(CHƯƠNG|Chương|PHẦN|\d{1,2}(\.\d{1,2})+\.?)\s", cuoi):
            ra.append(f"đề mục nằm cuối trang: “{cuoi[:60]}”")
        if max(than)[1] >= day - 1 and re.match(r"Bảng \d", cuoi) and len(cuoi) < 120:
            ra.append("tên bảng nằm cuối trang, bảng có thể ở trang sau")
    if any(a[0] < -2 or a[2] > trang.rect.width + 2 for a in anh):
        ra.append("hình tràn ra ngoài mép giấy")
    if any(b[2] > trang.rect.width + 1 for b in trang.get_text("blocks")):
        ra.append("chữ tràn ra ngoài mép giấy")
    return ra


def ra_anh(pdf, thu_muc, trang, dpi):
    try:
        import pymupdf
    except ImportError:
        pymupdf = None
    if not pymupdf:
        if not shutil.which("pdftoppm"):
            raise LoiDung("cần `pip install pymupdf` hoặc lệnh pdftoppm (Poppler) để tạo ảnh trang")
        r = chay(["pdftoppm", "-r", str(dpi), "-png", str(pdf), str(thu_muc / "page")])
        if r.returncode:
            raise LoiDung(f"pdftoppm: {r.stderr.strip()[:300]}")
        anh = sorted(thu_muc.glob("page-*.png"))
        chon = set(doc_trang(trang, len(anh)))
        for i, a in enumerate(anh, 1):
            a.replace(thu_muc / f"page-{i:03d}.png") if i in chon else a.unlink()
        return dict(tong=len(anh), anh=len(chon), ghep=0, xem=None, phong=None)
    try:
        d = pymupdf.open(pdf)
    except Exception as e:
        raise LoiDung(f"không mở được PDF: {e}") from e
    with d:
        if d.needs_pass:
            raise LoiDung("PDF có mật khẩu")
        chon, xem, phong = doc_trang(trang, len(d)), {}, set()
        for i in chon:
            t = d[i - 1]
            t.get_pixmap(dpi=dpi).save(thu_muc / f"page-{i:03d}.png")
            if n := nhan_xet(t, i, len(d)):
                xem[i] = n
            phong |= {f[3].split("+")[-1] for f in t.get_fonts()}
        ghep = 0
        for k in range(0, len(chon), MOT_ANH):
            nhom = chon[k:k + MOT_ANH]
            cot = min(4, len(nhom))
            o_r, o_c = 300, 430
            with pymupdf.open() as g:
                tr = g.new_page(width=cot * o_r, height=-(-len(nhom) // cot) * o_c)
                tr.draw_rect(tr.rect, color=None, fill=(0.55, 0.55, 0.55))
                for j, i in enumerate(nhom):
                    x, y = (j % cot) * o_r, (j // cot) * o_c
                    tr.insert_image(pymupdf.Rect(x + 5, y + 16, x + o_r - 5, y + o_c - 4), pixmap=d[i - 1].get_pixmap(dpi=60))
                    tr.insert_text((x + 8, y + 12), str(i), fontsize=11, color=(1, 1, 1))
                ghep += 1
                tr.get_pixmap(dpi=110).save(thu_muc / f"contact-sheet-{ghep}.png")
        return dict(tong=len(d), anh=len(chon), ghep=ghep, xem=xem, phong=sorted(phong))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep", type=Path)
    p.add_argument("-o", "--output", type=Path, required=True, help="thư mục chứa PDF và ảnh")
    p.add_argument("--pages", help="ví dụ 1-3,8; mặc định là tất cả")
    p.add_argument("--dpi", type=int, default=90)
    p.add_argument("--engine", choices=("auto", "libreoffice", "docker"), default="auto")
    p.add_argument("--pull", action="store_true", help="cho phép tải ảnh Docker nếu chưa có")
    a = p.parse_args()
    try:
        if not a.tep.is_file():
            raise LoiDung(f"không có tệp {a.tep}")
        if not 30 <= a.dpi <= 300:
            raise LoiDung("--dpi trong khoảng 30 đến 300")
        kieu = a.tep.suffix.lower()
        if kieu != ".pdf" and kieu not in DUOI:
            raise LoiDung(f"không nhận đuôi {kieu or '(trống)'}. Nhận: .pdf, {', '.join(sorted(DUOI))}")
        a.output.mkdir(parents=True, exist_ok=True)
        # Ảnh của lần chạy trước mà còn lại thì dễ xem nhầm trang cũ.
        for f in a.output.iterdir():
            if re.fullmatch(r"(page-\d+|contact-sheet-\d+)\.png", f.name):
                f.unlink()
        pdf = a.tep
        if kieu != ".pdf":
            pdf = a.output / f"{a.tep.stem}.pdf"
            print("Đổi sang PDF bằng", ra_pdf(a.tep, pdf, a.engine, a.pull))
        k = ra_anh(pdf, a.output, a.pages, a.dpi)
    except (LoiDung, OSError) as e:
        sys.exit(f"Lỗi: {e}")
    print(f"{k['tong']} trang, đã chụp {k['anh']} trang vào {a.output}" + (f", {k['ghep']} ảnh ghép" if k["ghep"] else ""))
    if k["phong"]:
        print("Phông trong PDF: " + ", ".join(k["phong"][:12]))
        if any("Liberation" in f for f in k["phong"]):
            print("  Liberation là phông thay cho Times New Roman/Arial, cùng bề rộng chữ nên ngắt dòng gần như Word.")
    if k["xem"] is not None:
        print("Trang nên xem kỹ:" if k["xem"] else "Không thấy trang nào bất thường theo hình học; vẫn phải mở ảnh ra xem.")
        for i, n in k["xem"].items():
            print(f"  trang {i}: {'; '.join(n)}")
    if kieu != ".pdf":
        print("LibreOffice có thể ngắt trang khác Word một chút. Số trang chính xác thì lấy từ PDF xuất bằng Word.")


if __name__ == "__main__":
    main()
