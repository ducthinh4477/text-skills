#!/usr/bin/env python3
"""Đối chiếu tài liệu tham khảo với CrossRef, DataCite, doi.org và arXiv.

  python3 verify_citations.py essay_references.json -o output.json
  python3 verify_citations.py references.bib                      # đọc thẳng BibTeX, BibLaTeX
  python3 verify_citations.py essay_references.json --manual manual-checks.json

Nội dung từng trích dẫn được gửi tới các dịch vụ trên để tra. Chỉ dùng thư viện chuẩn.

Trạng thái:
  VERIFIED_VALID        tiêu đề khớp, và tác giả hoặc năm khớp với bản ghi
  PARTIALLY_INACCURATE  có bản ghi nhưng tiêu đề, tác giả hoặc năm lệch
  ID_NOT_FOUND          DOI hoặc mã arXiv không tồn tại; phải tra tay trước khi gọi là bịa
  LINK_ALIVE            chỉ có liên kết và liên kết mở được; chưa đối chiếu nội dung
  NEEDS_MANUAL_SEARCH   tra tự động không khớp hoặc dịch vụ lỗi, chưa kết luận
  UNVERIFIABLE          trích dẫn thiếu tiêu đề và không có mã hay liên kết
"""
import argparse
import difflib
import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

TRANG_THAI = ("VERIFIED_VALID", "PARTIALLY_INACCURATE", "ID_NOT_FOUND", "LINK_ALIVE", "NEEDS_MANUAL_SEARCH", "UNVERIFIABLE")
UA = {"User-Agent": "text-skills-citation-check/1.0"}
KHOP, KHAC = 0.85, 0.5
DOI = re.compile(r"10\.\d{4,9}/[^\s\"“”<>,;]+")
ARXIV = re.compile(r"(?:arXiv[:\s]*|arxiv\.org/(?:abs|pdf)/|10\.48550/arXiv\.)(\d{4}\.\d{4,5}|[a-z\-]+(?:\.[A-Z]{2})?/\d{7})", re.I)
URL = re.compile(r"https?://[^\s,;\"“”<>]+")


class LoiMang(Exception):
    pass


def tai(url, lan=4):
    """Trả về (mã HTTP, nội dung). Chờ rồi thử lại khi bị giới hạn tần suất."""
    for i in range(lan):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                return r.status, r.read(3_000_000)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                return e.code, b""
            loi, cho = f"HTTP {e.code}", e.headers.get("Retry-After", "")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            loi, cho = str(e), ""
        if i < lan - 1:
            time.sleep(min(int(cho), 20) if cho.isdigit() else 2 ** i)
    raise LoiMang(f"{urllib.parse.urlsplit(url).netloc}: {loi}")


def chuan(s):
    s = html.unescape(re.sub(r"<[^>]+>", "", s or "")).replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", re.sub(r"-\s+", "", s)).split())


def giong(a, b):
    a, b = chuan(a), chuan(b)
    if not a or not b:
        return 0.0
    ta, tb = set(a.split()), set(b.split())
    return max(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), len(ta & tb) / len(ta | tb))


def tach(raw):
    """Tách mã, năm, tiêu đề trong ngoặc kép. Bỏ mã và ngày truy cập trước khi tìm năm."""
    t = re.sub(r"^\s*(?:\[\d+\]|\d{1,3}[.)])\s*", "", raw)
    doi, ax, url = DOI.search(t), ARXIV.search(t), URL.search(t)
    sach = ARXIV.sub(" ", URL.sub(" ", DOI.sub(" ", t)))
    sach = re.sub(r"(?i)(?:truy cập|accessed|retrieved|\[online\]).*", " ", sach)
    nam = re.findall(r"\b(19[5-9]\d|20\d{2})\b", sach)
    td = re.search(r"[“\"]([^”\"]{8,})[”\"]", t)
    return dict(chu=sach, doi=doi[0].rstrip(".)]") if doi else None, arxiv=ax[1] if ax else None,
                url=url[0].rstrip(".)]") if url else None, nam=int(nam[-1]) if nam else None,
                tieu_de=td[1].strip(" ,.") if td else "")


def so_khop(c, ban):
    """So trích dẫn với một bản ghi {tieu_de, tac_gia, nam}."""
    if c["tieu_de"]:  # nhiều trích dẫn bỏ phụ đề, nên so cả hai dạng
        diem = max(giong(c["tieu_de"], t) for t in {ban["tieu_de"], ban.get("tieu_de_chinh") or ban["tieu_de"]})
    else:  # không có ngoặc kép: tiêu đề bản ghi phải nằm trọn trong trích dẫn
        t, chu = chuan(ban["tieu_de"]), chuan(c["chu"])
        diem = 1.0 if len(t.split()) >= 3 and t in chu else giong(c["chu"], ban["tieu_de"])
    # Tên người Việt có họ đứng trước, nên tìm tên trong cả phần chữ thay vì chỉ lấy từ cuối.
    chu = set(chuan(c["chu"].replace(c["tieu_de"], " ") if c["tieu_de"] else c["chu"]).split())
    ten = [chuan(a).split() for a in ban["tac_gia"][:3]]
    tg = any(a and all(x in chu for x in a) for a in ten) if ten else None
    nam = None if not (c["nam"] and ban["nam"]) else abs(c["nam"] - ban["nam"]) <= 1
    return diem, tg, nam


def ket_luan(c, ban, nguon):
    diem, tg, nam = so_khop(c, ban)
    them = dict(source=nguon, matched_title=ban["tieu_de"], matched_year=ban["nam"], matched_id=ban["ma"],
                title_similarity=round(diem, 3), author_match=tg, year_match=nam)
    if diem < KHAC:
        return "PARTIALLY_INACCURATE", "Mã tồn tại nhưng trỏ tới tài liệu có tiêu đề khác", them
    lech = [t for t, v in (("tiêu đề", diem >= KHOP), ("tác giả", tg), ("năm", nam)) if v is False]
    if diem >= KHOP and (tg or nam) and not lech:
        return "VERIFIED_VALID", "Khớp bản ghi", them
    if diem >= KHOP and tg is None and nam is None:
        return "VERIFIED_VALID", "Khớp tiêu đề; bản ghi không có tác giả và năm để so", them
    return "PARTIALLY_INACCURATE", "Có bản ghi nhưng lệch " + (", ".join(lech) or "một phần"), them


def ban_crossref(m):
    nam = next((p[0][0] for k in ("published-print", "issued", "published-online")
                if (p := (m.get(k) or {}).get("date-parts")) and p[0] and p[0][0]), None)
    td = chinh = (m.get("title") or [""])[0]
    if m.get("subtitle") and chuan(m["subtitle"][0]) not in chuan(td):
        td += ": " + m["subtitle"][0]
    return dict(tieu_de=td, tieu_de_chinh=chinh, tac_gia=[a.get("family") or a.get("name", "") for a in m.get("author", [])], nam=nam, ma=m.get("DOI"))


def tra_doi(doi, tai=tai):
    q = urllib.parse.quote(doi)
    ma, b = tai(f"https://api.crossref.org/works/{q}")
    if ma == 200:
        return ban_crossref(json.loads(b)["message"]), "CrossRef"
    # CrossRef chỉ biết DOI do mình cấp. DOI của arXiv, Zenodo, dữ liệu nghiên cứu nằm ở DataCite.
    ma, b = tai(f"https://api.datacite.org/dois/{q}")
    if ma == 200:
        a = json.loads(b)["data"]["attributes"]
        return dict(tieu_de=(a.get("titles") or [{}])[0].get("title", ""), nam=a.get("publicationYear"), ma=a.get("doi"),
                    tac_gia=[x.get("familyName") or x.get("name", "").split(",")[0] for x in a.get("creators", [])]), "DataCite"
    ma, b = tai(f"https://doi.org/api/handles/{q}")
    if ma == 404:
        return None, "doi.org"
    if ma == 200 and json.loads(b).get("responseCode") == 1:
        raise LoiMang("DOI có thật nhưng CrossRef và DataCite không có thông tin để so")
    raise LoiMang(f"doi.org trả HTTP {ma}")


_lan_arxiv = [0.0]


def tra_arxiv(ma_ax, tai=tai):
    cho = 3 - (time.monotonic() - _lan_arxiv[0])  # arXiv đề nghị cách nhau 3 giây
    if cho > 0 and _lan_arxiv[0]:
        time.sleep(cho)
    ma, b = tai(f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(ma_ax)}")
    _lan_arxiv[0] = time.monotonic()
    if ma == 400:
        return None, "arXiv"
    if ma != 200:
        raise LoiMang(f"arXiv trả HTTP {ma}")
    A = "{http://www.w3.org/2005/Atom}"
    try:
        e = ET.fromstring(b).find(A + "entry")
    except ET.ParseError as x:
        raise LoiMang(f"arXiv trả nội dung lạ: {x}") from x
    if e is None or "api/errors" in (e.findtext(A + "id") or ""):
        return None, "arXiv"
    return dict(tieu_de=" ".join((e.findtext(A + "title") or "").split()), nam=int((e.findtext(A + "published") or "0")[:4]) or None,
                tac_gia=[(x.findtext(A + "name") or "").split()[-1] for x in e.findall(A + "author")], ma=ma_ax), "arXiv"


def tim_tieu_de(c, tai=tai):
    q = urllib.parse.quote((c["tieu_de"] or c["chu"])[:300])
    ma, b = tai(f"https://api.crossref.org/works?query.bibliographic={q}&rows=5")
    if ma != 200:
        raise LoiMang(f"CrossRef trả HTTP {ma}")
    ung = []
    for m in json.loads(b)["message"]["items"]:
        ban = ban_crossref(m)
        diem, tg, nam = so_khop(c, ban)
        if diem >= KHOP and (tg or nam):
            ung.append((diem + 0.1 * bool(tg) + 0.1 * bool(nam), ban))
    return max(ung, key=lambda x: x[0])[1] if ung else None


def kiem(raw, tai=tai):
    c, loi = tach(raw), []

    def ra(tt, ghi, them=None):
        return dict(status=tt, note=ghi, **(them or {}), **({"errors": loi} if loi else {}))

    khong_co = None
    for ma, tra, ten in ((c["arxiv"], tra_arxiv, "Mã arXiv"), (c["doi"], tra_doi, "DOI")):
        if not ma or (ten == "DOI" and c["arxiv"] and "arxiv" in ma.lower()):
            continue
        try:
            ban, nguon = tra(ma, tai)
            if ban:
                return ra(*ket_luan(c, ban, nguon))
            khong_co = khong_co or f"{ten} {ma} không tồn tại"
        except (LoiMang, KeyError, ValueError) as e:
            loi.append(str(e))
    if c["tieu_de"] or len(chuan(c["chu"]).split()) >= 6:
        try:
            ban = tim_tieu_de(c, tai)
            if ban:
                tt, ghi, them = ket_luan(c, ban, "CrossRef (tìm theo tiêu đề)")
                if khong_co:
                    tt, ghi = "PARTIALLY_INACCURATE", f"{khong_co}, nhưng có tài liệu trùng tiêu đề"
                return ra(tt, ghi, them)
        except (LoiMang, KeyError, ValueError) as e:
            loi.append(str(e))
    if khong_co:
        return ra("ID_NOT_FOUND", khong_co + "; cần tra tay trước khi kết luận")
    if c["url"]:
        try:
            ma, _ = tai(c["url"], 2)
            if ma == 200:
                return ra("LINK_ALIVE", "Liên kết mở được; chưa đối chiếu nội dung", dict(matched_id=c["url"]))
            loi.append(f"liên kết trả HTTP {ma}")
        except (LoiMang, ValueError) as e:
            loi.append(str(e))
    if not (c["tieu_de"] or c["doi"] or c["arxiv"] or c["url"]) and len(chuan(c["chu"]).split()) < 6:
        return ra("UNVERIFIABLE", "Trích dẫn quá thiếu thông tin để tra")
    return ra("NEEDS_MANUAL_SEARCH", "Tra tự động không khớp, cần tra tay")


# ---------- .bib ----------

DAU = dict(zip("'`^\"~=.uvHckrdb", "\u0301\u0300\u0302\u0308\u0303\u0304\u0307\u0306\u030c\u030b\u0327\u0328\u030a\u0323\u0331"))
CHU_LATEX = {"ss": "ß", "o": "ø", "O": "Ø", "l": "ł", "L": "Ł", "ae": "æ", "AE": "Æ", "oe": "œ", "OE": "Œ", "aa": "å", "AA": "Å", "dj": "đ", "DJ": "Đ", "i": "i", "j": "j"}


def bo_latex(s):
    """{\\"o} thành ö, \\emph{x} thành x, {GPU} thành GPU."""
    s = re.sub(r"\\(ss|ae|AE|oe|OE|aa|AA|dj|DJ|[oOlLij])(?![a-zA-Z])\s*(?:\{\})?", lambda m: CHU_LATEX[m[1]], s)
    s = re.sub(r"\\(['`^\"~=.]|[uvHckrdb](?=[\s{]))\s*\{?\s*([a-zA-ZÀ-ỹ])\s*\}?", lambda m: unicodedata.normalize("NFC", m[2] + DAU[m[1]]), s)
    s = re.sub(r"\\url\s*", "", s)
    s = re.sub(r"\\[a-zA-Z]+\s*", "", re.sub(r"\\([&%_#$])", r"\1", s))
    return " ".join(re.sub(r"[{}\\]", "", s.replace("~", " ").replace("--", "-")).split())


def doc_bib(chu):
    """Mỗi mục trong .bib thành {id: khóa trích dẫn, raw_citation}. Dạng chữ giống bản tách từ Word nên dùng chung cách tra."""
    chuoi, ra = {}, []

    def gia_tri(s, i):
        """Đọc giá trị {..}, "..", số hoặc tên @string, có thể nối bằng dấu #."""
        manh = []
        while True:
            i = re.compile(r"\s*").match(s, i).end()
            if s[i:i + 1] in ("{", '"'):
                dau, j, sau = s[i], i + 1, 0
                while j < len(s) and not (sau == 0 and s[j] == ("}" if dau == "{" else '"')):
                    sau += (s[j] == "{") - (s[j] == "}")
                    j += 2 if s[j] == "\\" else 1
                manh.append(s[i + 1:j])
                i = j + 1
            else:
                m = re.compile(r"[^\s,#})]*").match(s, i)
                manh.append(chuoi.get(m[0].lower(), m[0]))
                i = m.end()
            m = re.compile(r"\s*#").match(s, i)
            if not m:
                return "".join(manh), i
            i = m.end()

    dau = [(m.start(), m.end(), m[1].lower()) for m in re.finditer(r"(?m)^[ \t]*@\s*(\w+)\s*[{(]", chu)]
    for n, (_, i, loai) in enumerate(dau):
        het = dau[n + 1][0] if n + 1 < len(dau) else len(chu)
        s, truong = chu[i:het], {}
        if loai in ("comment", "preamble"):
            continue
        khoa, j = "", 0
        if loai != "string":
            m = re.match(r"\s*([^,\s]*)\s*,?", s)
            khoa, j = m[1], m.end()
        while m := re.compile(r"[\s,]*([\w-]+)\s*=").match(s, j):
            v, j = gia_tri(s, m.end())
            truong[m[1].lower()] = v
        if loai == "string":
            chuoi.update(truong)
            continue
        f = {k: bo_latex(v) if k not in ("doi", "url", "eprint") else v.strip().strip("{}").replace("\\_", "_").replace("\\%", "%") for k, v in truong.items()}
        lay = lambda *k: next((f[x] for x in k if f.get(x)), "")
        tg = re.sub(r"\s+and\s+others$", " et al.", lay("author", "editor", "organization", "institution"))
        ma = lay("eprint")
        phan = [re.sub(r"\s+and\s+", ", ", tg), f'"{t}"' if (t := lay("title").replace('"', "'")) else "", lay("journal", "journaltitle", "booktitle", "publisher", "school", "howpublished"),
                (re.findall(r"(?:19|20)\d\d", lay("year", "date")) or [""])[0], f"doi:{f['doi']}" if f.get("doi") else "",
                f"arXiv:{ma}" if ma and ("arxiv" in lay("archiveprefix", "eprinttype").lower() or re.fullmatch(r"\d{4}\.\d{4,5}(?:v\d+)?", ma)) else "", f.get("url", "")]
        ra.append(dict(id=khoa or str(len(ra) + 1), raw_citation=", ".join(x for x in phan if x)))
    if not ra:
        raise ValueError("tệp .bib không có mục nào")
    return ra


def tong_ket(kq):
    dem = {t: sum(r["status"] == t for r in kq) for t in TRANG_THAI}
    n = len(kq)
    return dict(total_citations=n, counts=dem, validity_rate_percent=round(100 * dem["VERIFIED_VALID"] / n, 1) if n else None,
                manual=sum("manual_evidence" in r for r in kq), details=kq)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep", type=Path, help="tệp *_references.json do parse_essay.py tạo, hoặc tệp .bib")
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--manual", type=Path, help='{"<id>": {"status": "...", "evidence": "..."}}; mục thiếu evidence bị bỏ qua')
    a = p.parse_args()
    try:
        ds = doc_bib(a.tep.read_text(encoding="utf-8-sig")) if a.tep.suffix.lower() == ".bib" else json.loads(a.tep.read_text(encoding="utf-8"))["citations"]
        tay = json.loads(a.manual.read_text(encoding="utf-8")) if a.manual else {}
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"Lỗi đọc đầu vào: {e!r}")
    kq = []
    for c in ds:
        r = dict(id=c["id"], raw_citation=c["raw_citation"], **kiem(c["raw_citation"]))
        m = tay.get(str(c["id"]))
        if m and m.get("evidence") and m.get("status") in TRANG_THAI:
            r.update(auto_status=r["status"], status=m["status"], manual_evidence=m["evidence"])
        elif m:
            print(f"  mục thủ công {c['id']} thiếu evidence hoặc sai status, bỏ qua", file=sys.stderr)
        kq.append(r)
        print(f"{c['id']:>3} {r['status']:<21} {r['note']}")
    t = tong_ket(kq)
    ra = a.output or a.tep.with_name(a.tep.stem + "_verified.json")
    ra.write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n{t['counts']['VERIFIED_VALID']}/{t['total_citations']} khớp bản ghi -> {ra}")
    if t["counts"]["ID_NOT_FOUND"] or t["counts"]["NEEDS_MANUAL_SEARCH"]:
        print("Còn mục phải tra tay. Không gọi một trích dẫn là bịa chỉ dựa vào kết quả này.")


if __name__ == "__main__":
    main()
