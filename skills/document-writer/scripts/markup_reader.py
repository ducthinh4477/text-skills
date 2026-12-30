"""Đọc chữ trong tệp .md, .tex mà không đụng tới mã: khối mã, công thức, lệnh, trích dẫn. Chỉ đọc, không ghi.

Tệp này có hai bản giống nhau, ở document-writer và document-parser. Sửa một bản thì chép sang bản kia.
"""
import re
from collections import Counter

RAO = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
MD_MOI = re.compile(r"\s*(?:#{1,6}\s|\||>|[-+*]\s|\d{1,3}[.)]\s|\[\d+\]|!\[|<)|(?: {4}|\t)")
DM_TEX = {"part": 1, "chapter": 1, "section": 2, "subsection": 3, "subsubsection": 4, "paragraph": 5, "subparagraph": 6}
# Môi trường chỉ có mã hoặc công thức, và lệnh có đối số không phải lời văn.
TEX_MA = r"verbatim\*?|Verbatim|lstlisting|minted|tikzpicture|algorithmic|filecontents\*?|comment"
TEX_CT = r"equation\*?|align\*?|gather\*?|multline\*?|eqnarray\*?|displaymath|math"
TEX_BO = set("""label includegraphics input include bibliography bibliographystyle addbibresource usepackage documentclass pagestyle thispagestyle
vspace hspace setlength addtolength setcounter addtocounter newcommand renewcommand providecommand newenvironment definecolor color graphicspath
geometry hypersetup lstset pagenumbering fontsize selectfont rule cline cmidrule multicolumn@ addcontentsline DeclareMathOperator lstinputlisting
theoremstyle newtheorem captionsetup linespread setstretch renewenvironment phantomsection hyphenation nocite""".split())
CITE = r"\\[a-zA-Z]*cite[a-zA-Z]*\*?(?:\s*\[[^\]]*\])*\s*\{[^{}]*\}"
REF = r"\\(?:eq|auto|c|C|page|name|v)?ref\*?\s*\{[^{}]*\}"


# ---------- Markdown ----------

def _md(chu):
    """(phần lời văn theo từng dòng, phần cần giữ nguyên). Dòng không phải lời văn thành None."""
    dong, giu = chu.splitlines(), Counter()
    ra, i, n = [None] * len(dong), 0, len(dong)
    if n and dong[0].strip() == "---":
        k = next((j for j in range(1, n) if dong[j].strip() in ("---", "...")), None)
        if k and all(not d.strip() or re.match(r"\s|#|-\s|[\w.-]+\s*:", d) for d in dong[1:k]):
            giu["phần khai báo đầu tệp", "\n".join(dong[1:k])] += 1
            i = k + 1
    while i < n:
        if (m := RAO.match(dong[i])) and not (m[1][0] == "`" and "`" in m[2]):
            k = next((j for j in range(i + 1, n) if re.fullmatch(r" {0,3}" + re.escape(m[1][0]) + "{%d,}\\s*" % len(m[1]), dong[j])), n)
            giu["khối mã", "\n".join(dong[i:k])] += 1
            i = k + 1
            continue
        if "<!--" in (d := re.sub(r"`[^`]*`", lambda x: "x" * len(x[0]), dong[i])):
            dau = d.index("<!--")
            k = next((j for j in range(i, n) if "-->" in (dong[j][dau + 4:] if j == i else dong[j])), None)
            if k is not None:
                truoc, sau = dong[i][:dau], dong[k][dong[k].index("-->", dau + 4 if k == i else 0) + 3:]
                giu["ghi chú ẩn", "\n".join(dong[i:k + 1])[dau:]] += 1
                dong[k] = truoc + sau
                i = k
                continue
        ra[i] = dong[i]
        i += 1
    for d in filter(None, ra):
        for m in re.findall(r"`([^`]+)`", d):
            giu["mã trong dòng", m] += 1
        for m in re.findall(r"\]\(\s*<?([^)\s>]+)|^\s*\[[^\]]+\]:\s*(\S+)|(?<![(<\w])(https?://[^\s)>]+)|<(https?://[^>]+)>", d):
            giu["liên kết, ảnh", next(filter(None, m)).rstrip(".,;")] += 1
        for m in re.findall(r"\[\^[^\]]+\]|\[@[^\]]+\]", d):
            giu["chú thích, trích dẫn", m] += 1
    return ra, giu


def doc_md(chu):
    """[(số dòng, chữ, là_đề_mục, trong_bảng)]. Dòng bị ngắt giữa câu cho vừa khung được nối lại."""
    ra, truoc = [], None
    for i, d in enumerate(_md(chu)[0]):
        if d is None or not d.strip():
            truoc = None
            continue
        t, dm, b = d.strip(), bool(re.match(r" {0,3}#{1,6}(?:\s|$)", d)), d.lstrip().startswith("|")
        if truoc and len(truoc) >= 60 and not re.search(r"(?:[.!?…:;]|  |\\)$", truoc) and not MD_MOI.match(d):
            ra[-1] = (ra[-1][0], ra[-1][1] + " " + t, False, False)
        else:
            ra.append((i, t, dm, b))
        truoc = None if dm or b else d
    return ra


# ---------- LaTeX ----------

def _nhom(s, i):
    """Vị trí ngay sau dấu đóng của nhóm {...} hoặc [...] bắt đầu ở i."""
    mo, dong, sau = s[i], {"{": "}", "[": "]"}[s[i]], 0
    j = i
    while j < len(s):
        if s[j] == "\\":
            j += 2
            continue
        sau += (s[j] == mo) - (s[j] == dong)
        j += 1
        if not sau:
            return j
    return len(s)


def _xuong(s):
    return "\n" * s.count("\n")


def _tex(chu):
    """(chữ đã bỏ mã và ghi chú, cùng số dòng với bản gốc; phần cần giữ nguyên)."""
    giu = Counter()

    def cat(loai, thay=""):
        def f(m):
            giu[loai, re.sub(r"\s+", " ", m[0])] += 1
            return thay + _xuong(m[0])
        return f

    s = re.sub(rf"(?s)\\begin\{{({TEX_MA})\}}.*?\\end\{{\1\}}", cat("khối mã"), chu)
    s = re.sub(r"\\(?:verb|lstinline)\*?([^\w\s{*])(.*?)\1", cat("mã trong dòng", " mã "), s)
    s = re.sub(r"(?m)(?<!\\)((?:\\\\)*)%.*$", r"\1", s)
    if m := re.search(r"\\begin\{document\}", s):
        giu["phần khai báo đầu tệp", re.sub(r"\s+", " ", s[:m.start()])] += 1
        s = _xuong(s[:m.end()]) + s[m.end():]
    s = re.sub(r"(?s)\\end\{document\}.*", "", s)
    s = re.sub(rf"(?s)\\begin\{{({TEX_CT})\}}.*?\\end\{{\1\}}|(?<!\\)\$\$.*?\$\$|(?<!\\)\\\[.*?\\\]", cat("công thức", " "), s)

    def trong_dong(m):
        giu["công thức", re.sub(r"\s+", " ", m[0])] += 1
        t = m[1] if m[1] is not None else m[2]
        so = re.sub(r"\\[,;! ]|[{}\s]", "", t).replace("\\%", "%").replace("\\pm", "±").replace("\\times", "×")
        return (so if re.fullmatch(r"[-+−±×<>=≈\d.,%]+", so) else "[công thức]") + _xuong(m[0])

    s = re.sub(r"(?s)(?<!\\)\$((?:\\.|(?!\n[ \t]*\n)[^$\\])+)\$|\\\((.*?)\\\)", trong_dong, s)
    s = re.sub(CITE, cat("trích dẫn", "[trích dẫn]"), s)
    for m in re.finditer(REF + r"|\\label\s*\{[^{}]*\}", s):
        giu["nhãn, tham chiếu", re.sub(r"\s+", "", m[0])] += 1
    for m in re.finditer(r"\\(?:includegraphics|input|include|bibliography|addbibresource|url|href)\s*(?:\[[^\]]*\])?\s*\{([^{}]*)\}", s):
        giu["liên kết, ảnh", m[1].strip()] += 1
    for m in re.finditer(r"\\(?:begin|end)\s*\{[^{}]*\}", s):
        giu["môi trường", re.sub(r"\s+", "", m[0])] += 1
    return re.sub(REF, "[tham chiếu]", s), giu


def _chu_tex(s):
    """Bỏ lệnh, giữ lời văn. Đề mục và hàng bảng được đánh dấu bằng ký tự điều khiển để tách dòng về sau."""
    ra, i, bang = [], 0, 0
    while i < len(s):
        c = s[i]
        if c != "\\":
            if c not in "{}":
                ra.append(" " if c == "~" else (" | " if c == "&" and bang else c))
            i += 1
            continue
        m = re.compile(r"\\([a-zA-Z@]+)\*?|\\(.)", re.S).match(s, i)
        if not m:
            break
        ten, i = m[1], m.end()
        if ten is None:
            k = m[2]
            if k == "\\":
                if o := re.compile(r"\*?\s*\[[^\]\n]*\]").match(s, i):
                    i = o.end()
                ra.append("\x03" if bang else " ")
            else:
                ra.append({",": " ", ";": " ", " ": " ", "\n": "\n", "!": "", "-": "", "/": ""}.get(k, k if k in "%&_#${}" else ""))
            continue
        doi = []
        while (g := re.compile(r"[ \t]*\n?[ \t]*(?=[{\[])").match(s, i)) and (s[g.end()] == "{" or not doi or ten == "begin"):
            if ten in ("left", "right") or ten == "item" and s[g.end()] == "{":
                break
            h = _nhom(s, g.end())
            doi.append((s[g.end()], s[g.end() + 1:h - 1], s[i:h]))
            i = h
            if ten in DM_TEX and doi[-1][0] == "{" or ten in ("caption", "footnote", "textbf", "textit", "emph", "text", "underline", "title", "author", "date", "url") and doi[-1][0] == "{":
                break
        xuong = _xuong("".join(x[2] for x in doi))
        ngoac = [x[1] for x in doi if x[0] == "{"]
        if ten in ("begin", "end"):
            t = ngoac[0].strip() if ngoac else ""
            bang += (1 if ten == "begin" else -1) if re.fullmatch(r"(?:tabular[x*y]?|longtable|tabu|array)", t) else 0
            bang = max(bang, 0)
            ra.append("\x02" + xuong)
        elif ten in DM_TEX and ngoac:
            ra.append("\x02\x01" + "#" * DM_TEX[ten] + " " + _chu_tex(ngoac[-1]).replace("\n", " ") + "\x02" + xuong)
        elif ten == "item":
            nhan = _chu_tex(doi[0][1]).strip() if doi else ""
            ra.append("\x02- " + (nhan + " " if re.search(r"\w", nhan) else ""))
        elif ten == "par":
            ra.append("\x02")
        elif ten in ("caption", "title", "footnote", "footnotetext") and ngoac:
            dau = "\x04" if ten.startswith("foot") else "\x02"
            ra.append(dau + re.sub(r"[\n\x02]", " ", _chu_tex(ngoac[-1])) + dau + xuong)
        elif ten == "href" and len(ngoac) > 1:
            ra.append(_chu_tex(ngoac[1]))
        elif ten == "multicolumn" and len(ngoac) > 2:
            ra.append(_chu_tex(ngoac[2]))
        elif ten == "bibitem":
            ra.append("\x02")
        elif ten in TEX_BO or ten.startswith("new") or ten.startswith("renew"):
            ra.append(xuong)
        elif ngoac:
            ra.append(_chu_tex(ngoac[-1]))
        elif doi:
            ra.append(xuong)
        else:
            ra.append({"ldots": "…", "dots": "…", "LaTeX": "LaTeX", "TeX": "TeX", "textbackslash": "\\", "percent": "%", "S": "§"}.get(ten, ""))
            if g := re.compile(r"[ \t]+").match(s, i):
                i = g.end() if not ra[-1] else i
    return "".join(ra)


def doc_tex(chu, khoa=False):
    """[(số dòng, chữ, là_đề_mục, trong_bảng)] của tệp LaTeX. Các dòng liền nhau là một đoạn. khoa=True giữ tên khóa trích dẫn."""
    if khoa:
        chu = re.sub(CITE + "|" + REF, lambda m: "[" + re.sub(r"\s+", "", m[0][m[0].rindex("{") + 1:-1]).replace(",", "; ").replace("_", r"\_") + "]" + _xuong(m[0]), chu)
    s = _chu_tex(_tex(chu)[0]).replace("``", "“").replace("''", "”").replace("---", "—").replace("--", "–")
    ra, dong = [], 0
    for khoi in re.split(r"(\n[ \t]*\n|\x02)", s):
        # các dấu xuống dòng của phần đã bỏ đứng đầu khối vẫn được đếm, để số dòng khớp với tệp gốc
        vi_tri = dong + (len(khoi) - len(khoi.lstrip())) and dong + khoi[:len(khoi) - len(khoi.lstrip())].count("\n")
        dong += khoi.count("\n")
        if "\x03" in khoi or " | " in khoi:
            j = vi_tri
            for h in khoi.split("\x03"):
                t = " ".join(h.split())
                if re.search(r"\w", t):
                    ra.append((j + h[:len(h) - len(h.lstrip())].count("\n") * (h is not khoi), f"| {t} |", False, True))
                j += h.count("\n")
            continue
        cuoi_trang = re.findall(r"\x04([^\x04]*)\x04", khoi)
        khoi = re.sub(r"\x04[^\x04]*\x04", "", khoi)
        t = re.sub(r" +([,.;:!?])", r"\1", " ".join(khoi.split()))
        if t.startswith("\x01"):
            ra.append((vi_tri, t[1:].strip(), True, False))
        elif re.search(r"\w", t):
            ra.append((vi_tri, t, False, False))
        ra += [(vi_tri, " ".join(c.split()), False, False) for c in cuoi_trang if re.search(r"\w", c)]
    return ra


def doc(chu, duoi):
    return (doc_tex if duoi.lower() == ".tex" else doc_md)(chu)


def phan_doi(goc, moi, duoi):
    """[(loại, mất, thêm)]: khối mã, liên kết, công thức, trích dẫn khác bản gốc. Sửa lời văn thì các phần này phải y nguyên."""
    lay = _tex if duoi.lower() == ".tex" else _md
    a, b = lay(goc)[1], lay(moi)[1]
    ra = {}
    for k, x, y in ((0, a, b), (1, b, a)):
        for (loai, chu), n in (x - y).items():
            ra.setdefault(loai, ([], []))[k].extend([chu] * n)
    return [(loai, *v) for loai, v in ra.items()]
