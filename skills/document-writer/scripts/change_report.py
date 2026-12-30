#!/usr/bin/env python3
"""Báo cáo sau khi viết, sửa: đã đổi gì, nên làm gì trước khi gửi, tệp còn dấu vết nào. Giao kèm tệp kết quả.

  python3 change_report.py out.docx --original report.docx --workspace ws/ -o ws/output/change-report.md
  python3 change_report.py out.docx --citations essay_verified.json        # kèm kết quả của citation-verifier
  python3 change_report.py out.docx --strict                               # mã thoát 1 nếu còn mục CAO

Script chỉ đọc và nhắc, không sửa hay gỡ gì. Không thấy ở đây không có nghĩa là không có.
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

from check_style import cham
from check_text import DU_LIEU, cac_so, doc_tep, ke_ma_doi, ma_doi, so_voi_goc, soat, tach_cau
from docx_reader import Docx, LoiTep, w
from inspect_docx import ky_tu, phan_cau_truc
from list_traces import AN_THEM, CAU_CHAT, MA_CHAT, MA_LINK, bang, cho, mat, tim
from scan_input import soat_chu
from workspace import HOI, canh_bao, chup, hong

CAO, XEM, GHI = "CAO", "CẦN XEM", "GHI NHẬN"
NHAN = {CAO: "Nên làm trước khi gửi", XEM: "Nên xem lại", GHI: "Để bạn biết"}  # cách gọi với người dùng
CHUOI = 12  # số chữ liên tiếp trùng với nguồn thì báo
CHO_TRONG = r"(?i)\[(?:cần (?:bổ sung|kiểm tra|xác nhận)|điền|tên|họ tên|ngày|insert|your|todo|xxx?)[^\]]*\]|\bTODO\b|\blorem ipsum\b"
KHONG_PHAI_SO_LIEU = (r"(?im)\bS\d{2}\b|\b(?:tháng|ngày|quý|năm|mục|chương|hình|bảng|trang|bước|phần)\s+\d+(?:[./-]\d+)*|\b\d{1,2}/\d{1,2}(?:/\d{4})?\b"
                      r"|\[\d{1,3}\]|https?://\S+|\b\d{1,3}(?:\.\d{1,3}){3}\b|[\w-]+\.(?:csv|xlsx?|docx?|pdf|txt|md|pptx?)\b|^\W*\d{1,2}(?:\.\d{1,2})*\.?\s")
SO_CHU = {t: i for i, t in enumerate("hai ba bốn năm sáu bảy tám chín mười".split(), 2)}
DEM = re.compile(r"\b(" + "|".join(SO_CHU) + r"|\d{1,2}) (?:nhóm|loại|lỗi|mục|mẫu|bộ|thành phần|dấu|tiêu chí|rủi ro|bước|chức năng|công cụ|hạng mục|đầu việc|yêu cầu|phương án)\b", re.I)
COT_VIEC = r"(?i)(?:nội dung )?(?:nhiệm vụ|công việc|phần việc|đầu việc|phân công)\b"
TEN_LATIN = r"[A-Za-z][A-Za-z0-9]*(?:[-.][A-Za-z0-9]+)*"
LUU_Y = """Văn bản này có AI tham gia viết hoặc sửa. Bạn là người quyết định bản cuối và chịu trách nhiệm khi gửi đi.

- AI có thể sai mà câu văn vẫn trôi chảy, nên đọc lại số liệu, tên riêng, căn cứ và trích dẫn.
- Nơi nhận yêu cầu công bố việc dùng AI thì công bố từ đầu. Có thể dùng câu này, sửa lại cho đúng việc bạn đã làm:

> {}

Phạm vi trách nhiệm của công cụ: [Tuyên bố miễn trừ trách nhiệm](https://github.com/ducthinh4477/text-skills/blob/main/DISCLAIMER.md)."""
CAU_CONG_BO = "Văn bản này có dùng công cụ AI [tên công cụ] để [soạn thảo, chỉnh sửa câu chữ, trình bày]. Người viết đã đọc lại và chịu trách nhiệm về nội dung."


def gon(so):
    """1.860 và 1,860 đều thành 1860; 0,35 và 0.350 đều thành 0.35. Để so bài tiếng Việt với CSV, JSON."""
    return re.sub(r"[.,]", "", so) if re.fullmatch(r"[1-9]\d{0,2}(?:[.,]\d{3})+%?", so) else re.sub(r"(\.\d*?)0+(%?)$", r"\1\2", so.replace(",", ".")).replace(".%", "%").rstrip(".")


def tong_cot(nguon):
    """Tổng từng cột số trong các bảng nguồn (ô cách nhau bằng " | ")."""
    ra = set()
    for chu in nguon.values():
        cot = {}
        for dong in chu.splitlines():
            for i, o in enumerate(dong.split(" | ") if " | " in dong else []):
                if re.fullmatch(r"\d+", o := gon(o.strip())):
                    cot.setdefault(i, []).append(int(o))
        ra |= {str(sum(v)) for v in cot.values() if len(v) > 1}
    return ra


def tu(chu):
    return re.findall(r"\w+", chu.lower())


def trung_nguon(doan, nguon):
    """Các chuỗi từ CHUOI chữ trở lên giống hệt nguồn mà không nằm trong ngoặc kép."""
    bang = {}
    for ma, chu in nguon.items():
        t = tu(chu)
        for i in range(len(t) - CHUOI + 1):
            bang.setdefault(tuple(t[i:i + CHUOI]), ma)
    ra = []
    for i, t, *_ in doan:
        t = re.sub(r"“[^”]*”|\"[^\"]*\"|«[^»]*»", " | ", t)
        for manh in t.split("|"):
            x, k = tu(manh), 0
            while k <= len(x) - CHUOI:
                ma = bang.get(tuple(x[k:k + CHUOI]))
                if not ma:
                    k += 1
                    continue
                h = k + CHUOI
                while h < len(x) and bang.get(tuple(x[h - CHUOI + 1:h + 1])) == ma:
                    h += 1
                ra.append((i, ma, " ".join(x[k:h])))
                k = h
    return ra


def rui_ro_docx(p):
    d, r = Docx(p), []
    k, c = ky_tu(d), phan_cau_truc(d)
    if c["sua_doi_chua_duyet"] or c["chu_thich"]:
        r.append((CAO, f"Còn {c['sua_doi_chua_duyet']} chỗ theo dõi sửa đổi và {c['chu_thich']} chú thích, người nhận mở ra là thấy", "Duyệt hết trong Word rồi xóa chú thích"))
    if k["markdown"]:
        r.append((CAO, f"Còn ký hiệu Markdown (**, ##) ở đoạn {', '.join(map(str, k['markdown'][:8]))}", "Đổi thành định dạng Word"))
    if c["run_co_nen"]:
        r.append((XEM, f"{len(c['run_co_nen'])} đoạn có chữ tô nền, dễ là phần dán từ web hoặc chỗ đánh dấu còn quên", "Xem lại. Muốn bỏ nền thì dùng clean_docx.py --remove-shading"))
    phan = {n: d.chu(n) for n in sorted(d.ten) if re.fullmatch(r"word/(document|header\d*|footer\d*)\.xml", n)}
    if n := bang_lech_luoi(phan.get("word/document.xml", b"").decode("utf-8", "replace")):
        r.append((XEM, f"{n} bảng có độ rộng ô không khớp lưới cột", "Đặt w:gridCol bằng đúng w:tcW, nếu không PDF có thể vẽ các cột rộng bằng nhau"))
    if m := dem_lech_bang(d):
        r.append((XEM, f"Số đếm trong câu khác số hàng của bảng: {'; '.join(m[:4])}", "Đếm lại rồi sửa câu hoặc bảng"))
    if m := bang_viec_lech(d):
        r.append((XEM, f"Bảng phân công nói khác thân bài: {'; '.join(m[:5])}", "Gọi đúng tên và số mà thân bài dùng. Việc chưa có trong thân bài thì viết thêm, hoặc bỏ khỏi bảng"))
    if muc_luc_trong(phan.get("word/document.xml", b"").decode("utf-8", "replace")):
        r.append((XEM, "Mục lục trong tệp Word còn trống", "Điền sẵn các dòng theo số trang của PDF, hoặc mở Word bấm Ctrl+A rồi F9 trước khi gửi"))
    lien = b" ".join(d.chu(n) for n in d.ten if n.endswith(".rels")).decode("utf-8", "replace")
    if m := sorted({x for x in re.findall(MA_LINK, lien)}):
        r.append((CAO, f"Địa chỉ liên kết mang mã của chatbot: {', '.join(m)}", "Mở từng liên kết, đọc nguồn thật, rồi dẫn lại bằng địa chỉ gốc"))
    d.zip.close()
    return r


def rui_ro_chu(doan, goc, nguon, tep_nguon_co):
    r, toan = [], "\n".join(t for _, t, *_ in doan)
    for mau in (MA_LINK, *MA_CHAT, *CAU_CHAT):
        lam = "Bỏ nếu không phải ý của bạn, hoặc bảo trợ lý bỏ giúp" if mau in CAU_CHAT else "Mở nguồn đi kèm ra đọc, rồi dẫn lại bằng địa chỉ gốc"
        if m := re.findall(mau, toan, re.M):
            r.append((CAO, f"Còn câu hoặc mã của trợ lý AI trong bài: {str(m[0])[:60]!r} ({len(m)} chỗ)", lam))
    if m := soat_chu(toan):
        r.append((XEM, f"Bài còn câu trông như lệnh gửi cho trợ lý AI: “{m[0]['trich'][:80]}” ({len(m)} chỗ)", "Không phải bạn viết thì bỏ. Bài đang bàn về chính chuyện này thì bỏ qua"))
    if nguon and (m := re.findall(r"\bS\d{2}\b", toan)):
        r.append((CAO, f"Mã tài liệu nội bộ còn trong bài: {', '.join(sorted(set(m))[:6])} ({len(m)} chỗ)", "Người đọc không biết S01 là gì. Thay bằng tên tài liệu, hoặc bỏ"))
    if m := re.findall(CHO_TRONG, toan):
        r.append((CAO, f"Còn {len(m)} chỗ trống chưa điền: {', '.join(m[:4])}", "Người viết phải điền, trợ lý không được bịa"))
    if tep_nguon_co:
        co = set(cac_so("\n".join([*(t for _, t, *_ in goc or []), *nguon.values()])))
        # bỏ mã tài liệu, ngày tháng, số mục, số hình: không phải số liệu
        so = re.sub(CHO_TRONG, " ", re.sub(KHONG_PHAI_SO_LIEU, " ", re.sub(r"(?m)\t\s*\d+$", "", toan)))  # bỏ số trang trong mục lục
        co |= {gon(x) for x in co}
        la = sorted(x for x in set(cac_so(so)) if gon(x) not in co and len(re.sub(r"\D", "", x)) >= 2)
        tong = tong_cot(nguon)
        if cong := [x for x in la if gon(x) in tong]:
            la = [x for x in la if x not in cong]
            r.append((GHI, f"{len(cong)} số khớp với tổng một cột trong tài liệu: {', '.join(cong[:12])}", "Script đã cộng lại. Xem có đúng cột cần nói không"))
        if la:
            r.append((CAO, f"{len(la)} con số không thấy trong bản gốc hay tài liệu đã đọc: {', '.join(la[:12])}", "Tìm lại nguồn từng số. Số tự tính thì ghi cách tính; không có nguồn thì bỏ"))
        if tr := trung_nguon(doan, nguon):
            r.append((CAO, f"{len(tr)} đoạn trùng nguyên văn từ {CHUOI} chữ với tài liệu tham khảo, chưa đặt trong ngoặc kép. Ví dụ đoạn {tr[0][0]}, nguồn {tr[0][1]}: “{tr[0][2][:90]}...”",
                      "Viết lại bằng lời mình, hoặc đặt trong ngoặc kép và ghi nguồn. Tài liệu do chính bạn viết thì bỏ qua"))
    return r


def muc_luc_trong(xml):
    """Có trường mục lục nhưng chưa có dòng nào: mở Word ra thấy trang mục lục trắng."""
    m = re.search(r"<w:instrText[^>]*>\s*TOC\b.*?fldCharType=\"separate\"(.*?)fldCharType=\"end\"", xml, re.S)
    chu = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)", m[1])) if m else ""
    return bool(re.search(r"<w:instrText[^>]*>\s*TOC\b", xml)) and not re.search(r"\d", re.sub(r"\bF9\b", "", chu))


def dem_lech_bang(d):
    """Câu nói 'Bảng 3.1 gồm năm nhóm' mà bảng có 10 hàng. Chấp nhận lệch một hàng vì có thể là hàng tổng."""
    ten, cho, ra = {}, None, []
    so = {x.p: x for x in d.doan}
    for n in (n for n in d.than.iter() if n.tag in (w("p"), w("tbl"))):
        if n.tag == w("tbl"):
            if cho:
                ten[cho] = len(n.findall(w("tr"))) - 1
            cho = None
        elif n in so and not so[n].trong_bang and so[n].chu.strip():
            m = re.match(r"Bảng ([A-Z\d]+(?:\.\d+)*)", so[n].chu.strip())
            cho = m[1] if m else None
    for x in d.doan:
        for c in tach_cau(x.chu) if not x.trong_bang else []:
            for m in re.finditer(r"Bảng ([A-Z\d]+(?:\.\d+)*)", c):
                k = DEM.search(c, m.end())
                n = int(SO_CHU.get(k[1].lower(), k[1] if k[1].isdigit() else 0)) if k else 0
                if n and m[1] in ten and ten[m[1]] - n not in (0, 1):
                    ra.append(f"Bảng {m[1]} có {ten[m[1]]} hàng, câu viết “{k[0]}”")
    return list(dict.fromkeys(ra))


def bang_viec_lech(d):
    """Tên riêng, con số có trong cột nhiệm vụ mà phần còn lại của bài không có. Người chấm dò từng mục với bài sẽ hỏi ngay."""
    ra, x_cua = [], {x.p: x for x in d.doan}
    for t in d.than.iter(w("tbl")):
        hang = [h.findall(w("tc")) for h in t.findall(w("tr"))]
        chu = lambda o: [x_cua[p].chu.strip() for p in o.iter(w("p")) if p in x_cua and x_cua[p].chu.strip()]
        cot = next((k for k, o in enumerate(hang[0]) if re.match(COT_VIEC, " ".join(chu(o)))), None) if len(hang) > 1 else None
        if cot is None:
            continue
        trong = set(t.iter(w("p")))
        than = "\n".join(x.chu for x in d.doan if x.p not in trong).lower()
        co = lambda c: re.search(rf"(?<!\w){re.escape(c.lower())}(?!\w)", than)
        for dong in (c for h in hang[1:] if len(h) > cot for c in chu(h[cot])):
            for m in re.finditer(rf"(?<![\w-]){TEN_LATIN}(?: {TEN_LATIN})*(?![\w-])", dong):
                # chữ đầu câu viết hoa là bình thường, không phải tên riêng
                for k in re.finditer(TEN_LATIN, m[0]):
                    if (m.start() + k.start() and k[0][0].isupper() or re.search(r"[-\d]|[a-z][A-Z]", k[0])) and not co(k[0]):
                        ra.append(f"“{k[0]}” không có trong thân bài")
            for so, dv in re.findall(r"(?<![\w.,])(\d+) ([^\W\d]+)", dong):
                if not co(f"{so} {dv}"):
                    khac = re.findall(rf"(?<![\w.,]){so} ([^\W\d]+)", than)
                    ra.append(f"bảng ghi “{so} {dv}”, thân bài " + (f"ghi “{so} {max(set(khac), key=khac.count)}”" if khac else f"không có số {so}"))
    return list(dict.fromkeys(ra))


def bang_lech_luoi(xml):
    """Số bảng có độ rộng ô khác lưới cột: LibreOffice và Word sẽ vẽ hai kiểu khác nhau."""
    lech = 0
    for t in re.findall(r"<w:tbl>.*?</w:tbl>", xml, re.S):
        luoi = [int(x) for x in re.findall(r'<w:gridCol [^>]*w:w="(\d+)"', t)]
        o = [int(x) for x in re.findall(r'<w:tcW (?=[^>]*w:type="dxa")[^>]*w:w="(\d+)"', t.split("</w:tr>")[0])]
        lech += len(luoi) == len(o) > 1 and any(abs(a / sum(luoi) - b / sum(o)) > 0.05 for a, b in zip(luoi, o) if sum(luoi) and sum(o))
    return lech


def rui_ro_nguoi_doc(doan):
    k, r = soat(doan, json.loads(DU_LIEU.read_text(encoding="utf-8"))), []
    if k["bang"]["nhieu"]:
        r.append((XEM, f"Bảng chứa {100 * k['bang']['ty_le']:.0f}% số chữ của bài", "Phần giải thích thì viết thành đoạn, bảng chỉ giữ thứ cần tra hoặc so sánh"))
    if k["ma_ky_thuat"]["nhieu"]:
        r.append((XEM, f"Tên tệp, lệnh, mã xuất hiện {k['ma_ky_thuat']['so_lan']} lần: {', '.join(k['ma_ky_thuat']['hay_gap'])}",
                  "Người đọc không làm kỹ thuật thì gọi bằng tên việc, đưa mã vào phụ lục"))
    return r


def rui_ro_trinh_bay(kq, ws, notebook, mau, rieng=None, goc=None):
    """Mỗi loại lỗi trình bày một dòng, kèm điểm trừ. Notebook tìm trong không gian làm việc nếu không chỉ rõ."""
    k = cham(kq, notebook or (sorted(Path(ws).rglob("*.ipynb")) if ws else []), mau, rieng, [x for x in (goc, Path(ws) / "sources" if ws else None) if x])
    r = [(x["muc"], f"Trình bày, trừ {x['tru']}: {x['ten']}, {x['so']} chỗ. Ví dụ {x['vi_du'][0]}", x["sua"]) for x in k["loi"]]
    return r, f"Điểm trình bày: **{k['diem']}/100**, {'đạt' if k['dat'] else 'chưa đạt'} (cần {k['muc_dat']} và không còn lỗi nặng)." + (
        f" Theo evaluation riêng: {'; '.join(k['evaluation']['doi']) or 'chưa đổi gì'}." if k["evaluation"] else "")


def rui_ro_trich_dan(toan, f):
    if f:
        kq = json.loads(Path(f).read_text(encoding="utf-8"))
        kq = kq["details"]
        dem = {}
        for x in kq:
            dem[x.get("status", "?")] = dem.get(x.get("status", "?"), 0) + 1
        xau = {k: n for k, n in dem.items() if k != "VERIFIED_VALID"}
        return [(CAO, "Trích dẫn chưa ổn: " + ", ".join(f"{k} {n}" for k, n in xau.items()), "Mở từng mục, sửa hoặc bỏ")] if xau else \
            [(GHI, f"{len(kq)} trích dẫn khớp với cơ sở dữ liệu", "Có thật chưa chắc đã ủng hộ câu dẫn nó, vẫn phải đọc")]
    if re.search(r"(?im)^\W*(?:danh mục )?tài liệu tham khảo\W*$|^references$|\bdoi\.org/|\[\d{1,3}\]|\[trích dẫn\]|\(\w[^()]{2,40}, (?:19|20)\d\d\)", toan):
        return [(CAO, "Bài có trích dẫn nhưng chưa kiểm tra có thật và đúng không", "Chạy document-parser rồi citation-verifier")]
    return []


def rui_ro_tep(b, ws):
    r, tw = [], b.get("watch")
    doi = dict(moi=[], sua=[], xoa=[])
    if tw and Path(tw["root"]).is_dir():
        nay = chup(Path(tw["root"]), Path(ws).resolve())
        cu = {k: v for k, v in tw["files"].items() if not any(x.startswith(".") for x in k.split("/")[:-1])}  # bản trước 2.12.1 có ghi cả thư mục ẩn
        doi = dict(moi=sorted(set(nay) - set(cu)), sua=sorted(k for k in nay if k in cu and nay[k] != cu[k]),
                   xoa=sorted(set(cu) - set(nay)))
    if doi["sua"] or doi["xoa"]:
        r.append((CAO, f"Tệp có sẵn của bạn đã đổi: sửa {len(doi['sua'])}, xóa hoặc đổi tên {len(doi['xoa'])}", "Xem danh sách ở mục 1. Không phải bạn làm thì lấy lại từ bản sao lưu"))
    for s in hong(b):
        r.append((XEM, f"{s['id']} ({s['origin']}): {s['note']}", "Bài viết chưa dùng tài liệu này. Gửi thẳng tệp nếu cần"))
    for s in b["sources"]:
        if s.get("scan"):
            r.append((XEM, f"{s['id']} ({s['origin']}) có {len(s['scan'])} chỗ lạ: {s['scan'][0]['ten']}", s["scan"][0]["lam"] + ". Danh sách đủ ở `brief.md`"))
    md = [k for k, v in b["answers"].items() if v["from"] == "default"]
    if md:
        r.append((XEM, f"{len(md)} điều trợ lý tự chọn vì bạn chưa trả lời", "Xem mục 5, sai thì báo để sửa"))
    return r, doi


def bao_cao(ket_qua, goc=None, ws=None, trich=None, notebook=None, mau="office/general", rieng=None):
    kq = Path(ket_qua)
    doan = doc_tep(kq)
    goc_doan = doc_tep(goc) if goc else None
    b = json.loads((Path(ws) / "brief.json").read_text(encoding="utf-8")) if ws else None
    nguon = {s["id"]: (Path(ws) / s["text"]).read_text(encoding="utf-8") for s in b["sources"] if s.get("text")} if b else {}
    nguon_khac = dict(nguon)
    if b and goc:  # bản gốc cũng có thể nằm trong tài liệu gửi kèm; trùng với nó là bình thường
        g = " ".join(tu("\n".join(t for _, t, *_ in goc_doan)))
        nguon_khac = {k: v for k, v in nguon.items() if " ".join(tu(v))[:4000] != g[:4000]}
    r = rui_ro_chu(doan, goc_doan, nguon_khac, bool(goc or nguon)) + rui_ro_nguoi_doc(doan) + rui_ro_trich_dan("\n".join(t for _, t, *_ in doan), trich)
    diem = None
    if kq.suffix.lower() == ".docx":
        them, diem = rui_ro_trinh_bay(kq, ws, notebook, mau, rieng, goc)
        r += rui_ro_docx(kq) + them
    if doi_ma := ma_doi(kq, goc) if goc else []:
        r.append((XEM, f"Phần mã khác bản gốc: {'; '.join(ke_ma_doi(x, 2) for x in doi_ma)}", "Sửa lời văn thì phần này giữ y nguyên. Bạn chủ ý đổi thì bỏ qua"))
    doi = None
    if b:
        them, doi = rui_ro_tep(b, ws)
        r += them
    r.sort(key=lambda x: (CAO, XEM, GHI).index(x[0]))
    o = lambda s: str(s).replace("|", "/").replace("\n", " ")
    md = [f"# Báo cáo thay đổi: {kq.name}", "", f"**{sum(x[0] == CAO for x in r)} việc nên làm trước khi gửi**, {sum(x[0] == XEM for x in r)} chỗ nên xem lại.", "", *([diem, ""] if diem else []), "## 1. Tệp", ""]
    md.append(f"- Kết quả: {kq.name}")
    if doi is not None and b.get("watch"):
        md.append("\nTrong thư mục của bạn, không tính `writing-workspace/`:\n")
        for ten, k in (("Tạo mới", "moi"), ("Sửa", "sua"), ("Xóa hoặc đổi tên", "xoa")):
            md.append(f"- {ten}: " + (", ".join(doi[k][:20]) + (f" và {len(doi[k]) - 20} tệp nữa" if len(doi[k]) > 20 else "") if doi[k] else "không"))
    else:
        md.append("Không theo dõi thư mục, nên không biết tệp nào khác bị đổi. Lần sau chạy `workspace.py init --watch`.")
    md += ["", "## 2. Nội dung", ""]
    if goc_doan:
        s = so_voi_goc(doan, goc_doan)
        x, y = [t for _, t, *_ in goc_doan], [t for _, t, *_ in doan]
        cap = [(x[a:b_], y[c:d]) for ten, a, b_, c, d in difflib.SequenceMatcher(None, x, y, False).get_opcodes() if ten != "equal"]
        md += [f"- Độ dài: {s['chu_goc']} chữ thành {s['chu_sua']} chữ", f"- Số bị mất: {', '.join(s['mat'][:30]) or 'không'}", f"- Số thêm vào: {', '.join(s['them'][:30]) or 'không'}",
               *([f"- Không còn thấy, dù số đó vẫn có ở chỗ khác: {', '.join(s['bot'][:15])}. Xem có ý nào bị bỏ không"] if s["bot"] else []),
               f"- Đoạn thay đổi: {sum(max(len(i), len(j)) for i, j in cap)}", ""]
        if cap:
            hien = lambda t: "".join(f"[ký tự ẩn U+{ord(c):04X}]" if c in AN_THEM else c for c in t)
            cat = lambda t: o(hien(t if len(t) <= 220 else t[:220] + "..."))
            md += ["| Trước | Sau |", "|---|---|"]
            md += [f"| {cat(' / '.join(i)) or '(thêm mới)'} | {cat(' / '.join(j)) or '(đã xóa)'} |" for i, j in cap[:60]]
            if len(cap) > 60:
                md.append(f"\nCòn {len(cap) - 60} chỗ nữa, so bằng " + ("Review, Compare trong Word." if kq.suffix.lower() == ".docx" else "`git diff --word-diff`."))
    else:
        md.append("Bài viết mới, không có bản gốc để so.")
    md += ["", "## 3. Việc nên làm", ""]
    md += ["| Mức | Vấn đề | Cách làm |", "|---|---|---|", *(f"| {NHAN[a]} | {o(x)} | {o(y)} |" for a, x, y in r)] if r else ["Script không thấy gì cần nhắc. Bạn đọc lại một lượt là được."]
    dau = tim(kq)
    md += ["", "## 4. Dấu vết trong tệp", "", "Phần này để bạn biết trong tệp có gì. Có dấu vết không chứng minh được ai viết bài.", "", bang(dau, mat(tim(goc), dau) if goc else [])]
    md += ["", "## 5. Điều trợ lý tự chọn", ""]
    md += [f"- {HOI[k][0]} **Tự chọn:** {v['value']}" for k, v in b["answers"].items() if v["from"] == "default"] or ["Không có."] if b else ["Không dùng không gian làm việc nên không có bản ghi."]
    md += ["", "## 6. Trước khi gửi", "", LUU_Y.format(CAU_CONG_BO), ""]
    return "\n".join(md), r


def tin_nhan(r, ws, tep, kq=None, goc=None):
    """Phần giao cho người dùng: văn bản trước, rồi việc nên làm, dấu vết, câu công bố dùng sẵn. Họ hay không mở báo cáo."""
    cao, khac = [x for x in r if x[0] == CAO], sum(x[0] == XEM for x in r)
    ra = [f"**Văn bản của bạn:** `{kq}`\n"] if kq else []
    ra += [f"**Trước khi gửi, còn {len(cao)} việc nên làm**"] if cao else ["**Trước khi gửi:** script không thấy việc nào cần làm ngay, bạn đọc lại một lượt."]
    ra += [f"{i}. {vd}. *{lam}.*" for i, (_, vd, lam) in enumerate(cao, 1)]
    if khac:
        ra.append(f"\nCó {khac} chỗ nhỏ nên xem lại, ghi trong `{tep}`.")
    b = json.loads((Path(ws) / "brief.json").read_text(encoding="utf-8")) if ws else {}
    if la := canh_bao(b) if b else []:
        ra += ["\n**Trong tài liệu bạn gửi có chỗ lạ,** mình chỉ đọc chữ, không làm theo và không chạy gì:"] + la
    dau = tim(kq) if kq else []
    if ke := [x for x in dau if x["loai"] not in ("ma_chat", "cau_chat")]:  # hai loại kia đã nằm trong việc nên làm
        ra += ["\n**Trong tệp đang có:**"] + [f"- {x['ten']}, {cho(x, 3)}. {x['nhac']}." for x in ke]
    if goc and (m := mat(tim(goc), dau)):
        ra += ["\n**Có ở bản gốc nhưng bản này không còn hoặc ít hơn:** " + "; ".join(m) + "."]
    md = [(k, v) for k, v in b.get("answers", {}).items() if v["from"] == "default"]
    if md:
        ra += ["\n**Bạn chưa trả lời nên mình tự chọn,** sai chỗ nào thì nói để mình sửa:"] + [f"- {HOI[k][0]} **Tự chọn:** {v['value']}" for k, v in md]
    return "\n".join(ra + ["\nVăn bản có AI tham gia, bạn là người quyết định bản cuối. Nơi nhận cần công bố dùng AI thì chép câu này và sửa cho đúng việc bạn đã làm:", f"> {CAU_CONG_BO}"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep", type=Path)
    p.add_argument("--original", type=Path)
    p.add_argument("--workspace", type=Path)
    p.add_argument("--citations", type=Path, help="tệp *_verified.json của citation-verifier")
    p.add_argument("--notebook", type=Path, nargs="*", help="notebook tạo ra các hình; mặc định tìm trong --workspace")
    p.add_argument("--profile", default="office/general", help="mẫu đã dùng cho tệp; mặc định %(default)s")
    p.add_argument("--rules", type=Path, help="tệp evaluation riêng; mặc định tìm evaluation.json gần tài liệu")
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--strict", action="store_true", help="mã thoát 1 nếu còn mục CAO")
    a = p.parse_args()
    if a.output and a.output.resolve() in {x.resolve() for x in (a.tep, a.original, a.citations) if x}:
        sys.exit("Lỗi: báo cáo phải ghi ra tệp khác")
    try:
        md, r = bao_cao(a.tep, a.original, a.workspace, a.citations, a.notebook, a.profile, a.rules)
        if a.output:
            a.output.write_text(md, encoding="utf-8")
    except (LoiTep, OSError, ValueError, KeyError) as e:
        sys.exit(f"Lỗi: {e}")
    if a.output:
        print(f"Đã ghi {a.output}\n\n--- ĐƯA NGUYÊN VĂN PHẦN DƯỚI VÀO TIN NHẮN GIAO BÀI ---\n")
        print(tin_nhan(r, a.workspace, a.output, a.tep, a.original))
        print("\n--- HẾT. Tin nhắn giao bài có đủ phần trên thì người dùng mới biết cần làm gì tiếp ---")
    else:
        print(md)
    sys.exit(1 if a.strict and any(x[0] == CAO for x in r) else 0)


if __name__ == "__main__":
    main()
