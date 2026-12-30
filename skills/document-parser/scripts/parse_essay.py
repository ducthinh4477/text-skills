#!/usr/bin/env python3
"""Chuyển tiểu luận .docx, .pdf, .tex hoặc .md thành Markdown và tách danh mục tài liệu tham khảo. .docx, .pdf có mốc trang.

  python3 parse_essay.py essay.docx -o output/
  python3 parse_essay.py bai1.pdf bai2.docx -o output/

.docx, .tex, .md chỉ cần Python. .pdf cần PyMuPDF (pip install pymupdf) hoặc lệnh pdftotext của Poppler.
Kết quả: <name>.md và <name>_references.json.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from docx_reader import Docx, LoiTep, w
from markup_reader import _md, doc_tex

DE_MUC_TLTK = re.compile(r"(?i)^(?:#+\s*)?(?:(?:chương\s+)?\d+[.:]?\s+)?(?:danh mục\s+)?"
                         r"(?:tài liệu tham khảo|references|bibliography)\s*:?$")
HET_TLTK = re.compile(r"(?i)^(?:#+\s*)?(?:phụ lục|appendix)\b")
MUC = re.compile(r"^(?:\[\d+\]|\d{1,3}[.)])\s+")
SO_TRANG = re.compile(r"^(?:\d{1,3}|[ivxlc]{1,6})$", re.I)


def moc_trang(so, tong=None, in_=""):
    return f"<!-- TRANG {so}" + (f"/{tong}" if tong else "") + (f" | tr. in: {in_}" if in_ else "") + " -->"


# ---------- .docx ----------

class DemSo:
    """Tính lại số thứ tự tự động của Word ([1], 1.2...), vì số này không nằm trong chữ."""

    def __init__(self, cap_ds):
        self.cap_ds, self.dem = cap_ds, {}

    def nhan(self, ds):
        ma, cap, kieu, mau, bat_dau = ds
        if kieu in ("bullet", "none"):
            return "-" if kieu == "bullet" else ""
        d = self.dem.setdefault(ma, {})
        d[cap] = d.get(cap, bat_dau - 1) + 1
        for sau in [c for c in d if c > cap]:
            del d[sau]

        def thay(m):
            c = int(m[1]) - 1
            k = self.cap_ds.get((ma, str(c)), ("decimal", "", 1))
            return dang_so(d.get(c, k[2]), k[0])

        return re.sub(r"%(\d)", thay, mau)


def dang_so(n, kieu):
    if kieu in ("lowerLetter", "upperLetter"):
        c = chr(ord("a") + (n - 1) % 26) * ((n - 1) // 26 + 1)
        return c.upper() if kieu == "upperLetter" else c
    if kieu in ("lowerRoman", "upperRoman"):
        ra = ""
        for v, k in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"),
                     (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
            while n >= v:
                ra, n = ra + k, n - v
        return ra.upper() if kieu == "upperRoman" else ra
    return str(n)


def doc_docx(tep):
    d = Docx(tep)
    theo_nut = {id(x.p): x for x in d.doan}
    dem, dong, trang = DemSo(d.cap_ds), [], 1

    def ngat(p):
        return sum(1 for _ in p.iter(w("lastRenderedPageBreak")))

    def duyet(nut):
        nonlocal trang
        for con in nut:
            if con.tag == w("p"):
                x = theo_nut[id(con)]
                n = ngat(con)
                if n:
                    trang += n
                    dong.append(("trang", moc_trang(trang)))
                chu = " ".join(x.chu.split())
                if not chu:
                    continue
                cap, ds = x.cap_de_muc(), x.danh_sach()
                nhan = dem.nhan(ds) if ds else ""
                if cap:
                    dong.append(("de_muc", "#" * min(cap, 6) + " " + f"{nhan} {chu}".strip()))
                else:
                    dong.append(("chu", ("  " * ds[1] if ds else "") + f"{nhan} {chu}".strip()))
            elif con.tag == w("tbl"):
                hang = []
                for tr in con.findall(w("tr")):
                    trang += ngat(tr)
                    o = [" ".join(" ".join(theo_nut[id(p)].chu.split()) for p in tc.iter(w("p")) if id(p) in theo_nut).strip()
                         for tc in tr.iter(w("tc"))]
                    hang.append("| " + " | ".join(c.replace("|", "\\|") for c in o) + " |")
                if hang:
                    hang.insert(1, "|" + "---|" * (hang[0].count(" | ") + 1))
                    dong.append(("bang", "\n".join(hang)))
            elif con.tag in (w("sdt"), w("sdtContent"), w("ins"), w("smartTag")):
                duyet(con)

    duyet(d.than)
    than, tk, trong = [moc_trang(1)], [], False
    for loai, t in dong:
        if DE_MUC_TLTK.match(t.strip()):  # lấy danh mục cuối cùng; đề cương đính kèm có thể có danh mục riêng
            than, tk, trong = than + tk, [], True
        elif trong and (loai == "de_muc" or HET_TLTK.match(t.strip())):
            trong = False
        (tk if trong else than).append(t)
    muc = [t.strip() for t in tk[1:] if not t.startswith(("<!--", "|")) and len(t) > 10]
    if sum(bool(MUC.match(t)) for t in muc) >= 2:  # danh mục có đánh số thì dòng không số không phải một mục
        muc = [t for t in muc if MUC.match(t)]
    return dict(dinh_dang="docx", so_trang=trang, trang_gan_dung=True, than="\n\n".join(than), tham_khao="\n\n".join(tk)), muc


# ---------- .pdf ----------

def trang_pdf(tep):
    try:
        try:
            import pymupdf
        except ImportError:  # bản PyMuPDF cũ chỉ có tên fitz
            import fitz as pymupdf
    except ImportError:
        pymupdf = None
    if pymupdf:
        try:
            with pymupdf.open(tep) as f:
                return [p.get_text("text") for p in f]
        except RuntimeError as e:
            raise LoiTep(f"Không đọc được PDF: {e}") from e
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-enc", "UTF-8", str(tep), "-"], capture_output=True, timeout=300)
        if r.returncode:
            raise LoiTep(f"pdftotext lỗi: {r.stderr.decode(errors='replace')[:200]}")
        t = r.stdout.decode("utf-8", errors="replace").split("\f")
        return t[:-1] if t and not t[-1].strip() else t
    raise LoiTep("Đọc PDF cần PyMuPDF (pip install pymupdf) hoặc lệnh pdftotext")


def cap_de_muc_pdf(d):
    """PDF không có kiểu đề mục nên phải đoán: dòng ngắn, đánh số, không kết thúc bằng dấu câu."""
    if len(d) > 90 or re.search(r"[.,;:]$|\.{4,}", d):
        return 0
    if re.match(r"CHƯƠNG\s+\d+\b(?!\s*\))|Chương\s+\d+\s*[.:]\s+\S|PHẦN\s+[A-Z\d]+\b|[IVX]+\.\s+[A-ZÀ-Ỹ]", d):
        return 1
    m = re.match(r"(\d+(?:\.\d+){1,3})\.?\s+[A-ZĐÀ-Ỹ]", d)
    return m[1].count(".") + 1 if m else 0


def doc_pdf(tep):
    trang = trang_pdf(tep)
    if sum(len(t.strip()) for t in trang) < 50 * len(trang):
        print("  [!] PDF có rất ít chữ, có thể là bản quét; cần nhận dạng chữ (OCR) trước", file=sys.stderr)
    dong = [[x.strip() for x in t.splitlines() if x.strip()] for t in trang]
    # Đề mục thật là chỗ khớp cuối cùng; chỗ khớp trước đó thường là dòng trong mục lục.
    vi_tri = [(i, j) for i, ds in enumerate(dong) for j, x in enumerate(ds) if DE_MUC_TLTK.match(x)]
    bat_dau = vi_tri[-1] if vi_tri else (len(dong), 0)
    than, tk, trong = [], [], False
    for i, ds in enumerate(dong):
        in_ = ""
        cuoi = len(ds) - 1
        for j in (0, cuoi):
            if ds and SO_TRANG.match(ds[j]) and (i, j) != bat_dau:
                in_ = ds[j]
                ds[j] = ""
                break
        (tk if trong else than).append("\n" + moc_trang(i + 1, len(dong), in_) + "\n")
        for j, x in enumerate(ds):
            if (i, j) == bat_dau:
                trong = True
            elif trong and HET_TLTK.match(x):
                trong = False
            if x:
                c = 0 if trong else cap_de_muc_pdf(x)
                (tk if trong else than).append(f"\n{'#' * c} {x}\n" if c else x)
    muc, danh_so = [], any(MUC.match(x) for x in tk)
    for x in tk[1:]:
        if x.strip().startswith("<!--") or not x.strip():
            continue
        if MUC.match(x) or not muc or not danh_so:
            muc.append(x)
        else:
            muc[-1] += " " + x
    return dict(dinh_dang="pdf", so_trang=len(dong), trang_gan_dung=False, than="\n".join(than), tham_khao="\n".join(tk)), muc


# ---------- .md, .tex ----------

def doc_chu(tep):
    try:
        return tep.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as e:
        raise LoiTep("Tệp không phải UTF-8; mở bằng trình soạn thảo rồi lưu lại dạng UTF-8") from e


def ghep_muc(dong):
    """Gộp các dòng của danh mục thành từng mục. Có đánh số hoặc gạch đầu dòng thì dòng không có dấu là phần nối của mục trước."""
    dau = re.compile(MUC.pattern + r"|^[-*+]\s+")
    co_dau, muc, moi = any(dau.match(d.strip()) for d in dong), [], True
    for d in (x.strip() for x in dong):
        if not d:
            moi = True
        elif dau.match(d) or not muc or (moi and not co_dau):
            muc.append(re.sub(r"^[-*+]\s+", "", d))
            moi = False
        else:
            muc[-1] += " " + d
    return [m for m in muc if len(m) > 10]


def doc_markdown(tep):
    """Giữ nguyên Markdown gốc, kể cả bảng và khối mã; chỉ tách danh mục tham khảo cuối cùng."""
    chu = doc_chu(tep)
    dong, van = chu.splitlines(), _md(chu)[0]
    tim = lambda t: DE_MUC_TLTK.match(re.sub(r"[*_]{2}", "", (t or "").strip()))
    dau = max((i for i, t in enumerate(van) if tim(t)), default=None)
    if dau is None:
        return dict(dinh_dang="md", so_trang=None, trang_gan_dung=False, than=chu, tham_khao=""), []
    cuoi = next((i for i in range(dau + 1, len(dong)) if van[i] and (re.match(r"#{1,6}\s", van[i]) or HET_TLTK.match(van[i].strip()))), len(dong))
    return dict(dinh_dang="md", so_trang=None, trang_gan_dung=False, than="\n".join(dong[:dau] + dong[cuoi:]),
                tham_khao="\n".join(dong[dau:cuoi])), ghep_muc([t or "" for t in van[dau + 1:cuoi]])


def doc_latex(tep):
    chu = re.sub(r"(?m)(?<!\\)((?:\\\\)*)%.*$", r"\1", doc_chu(tep))
    muc = []
    if m := re.search(r"(?s)\\begin\{thebibliography\}\s*(?:\{[^{}]*\})?(.*?)\\end\{thebibliography\}", chu):
        for i, x in enumerate(re.split(r"\\bibitem\s*(?:\[[^\]]*\])?\s*\{[^{}]*\}", m[1])[1:], 1):
            muc.append(f"[{i}] " + " ".join(t for _, t, *_ in doc_tex(x)))
    ra, truoc = [], False
    for _, t, _, bang in doc_tex(re.sub(r"(?s)\\begin\{thebibliography\}.*?\\end\{thebibliography\}", "", doc_chu(tep)), khoa=True):
        if bang and truoc:
            ra[-1] += "\n" + t
        else:
            ra.append(t + ("\n|" + "---|" * (t.count(" | ") + 1) if bang else ""))
        truoc = bang
    ngoai = [x.strip() for m in re.findall(r"\\(?:bibliography|addbibresource)\s*(?:\[[^\]]*\])?\{([^{}]*)\}", chu) for x in m.split(",")]
    if ngoai:
        print("  Danh mục nằm ở tệp riêng: " + ", ".join(x if x.endswith(".bib") else x + ".bib" for x in ngoai) + ". Đưa thẳng tệp .bib cho verify_citations.py", file=sys.stderr)
    if con := re.findall(r"\\(?:input|include|subfile)\s*\{([^{}]*)\}", chu):
        print(f"  [!] Bài còn nằm ở {len(con)} tệp khác: {', '.join(con[:8])}. Chạy script với cả các tệp đó", file=sys.stderr)
    return dict(dinh_dang="tex", so_trang=None, trang_gan_dung=False, than="\n\n".join(ra),
                tham_khao="\n\n".join(["## Tài liệu tham khảo", *muc]) if muc else ""), muc


DOC = {".docx": doc_docx, ".pdf": doc_pdf, ".md": doc_markdown, ".tex": doc_latex}


def xu_ly(tep, ra):
    duoi = tep.suffix.lower()
    if duoi == ".bib":
        raise LoiTep("Tệp .bib không cần chuyển, đưa thẳng cho verify_citations.py của citation-verifier")
    if duoi not in DOC:
        raise LoiTep(f"Không hỗ trợ {duoi or 'tệp không đuôi'}; tệp .doc phải lưu lại thành .docx")
    k, muc = DOC[duoi](tep)
    ra.mkdir(parents=True, exist_ok=True)
    md, js = ra / f"{tep.stem}.md", ra / f"{tep.stem}_references.json"
    if md.resolve() == tep.resolve():
        raise LoiTep("Thư mục kết quả trùng với thư mục chứa tệp gốc, ghi vào sẽ mất bản gốc. Chọn thư mục khác bằng -o")
    trang = "không có, dẫn theo mục" if k["so_trang"] is None else f"{k['so_trang']}" + (" (ước lượng theo lần Word lưu gần nhất)" if k["trang_gan_dung"] else "")
    md.write_text(f"# {tep.name}\n\n- Số trang: {trang}\n- Định dạng: {k['dinh_dang']}\n\n{k['than']}\n\n"
                  + (k["tham_khao"] or "<!-- Không thấy mục tài liệu tham khảo -->") + "\n", encoding="utf-8")
    js.write_text(json.dumps(dict(source_file=tep.name, total_citations_found=len(muc),
                                  citations=[dict(id=i, raw_citation=t) for i, t in enumerate(muc, 1)]),
                             ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{tep.name}: số trang {trang}, {len(muc)} tài liệu tham khảo -> {md}, {js}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep", nargs="+", type=Path)
    p.add_argument("-o", "--output", type=Path, default=Path("parsed"))
    a = p.parse_args()
    hong = 0
    for t in a.tep:
        try:
            xu_ly(t, a.output)
        except (LoiTep, OSError, RuntimeError, subprocess.TimeoutExpired) as e:
            hong += 1
            print(f"Lỗi {t}: {e}", file=sys.stderr)
    sys.exit(1 if hong else 0)


if __name__ == "__main__":
    main()
