#!/usr/bin/env python3
"""Báo cáo sau khi viết, sửa: đã đổi gì, còn rủi ro nào. Giao kèm tệp kết quả.

  python3 change_report.py out.docx --original report.docx --workspace ws/ -o ws/output/change-report.md
  python3 change_report.py out.docx --citations essay_verified.json        # kèm kết quả của citation-verifier
  python3 change_report.py out.docx --strict                               # mã thoát 1 nếu còn mục CAO

Script chỉ đọc và báo, không tự gỡ dấu vết nào. Không thấy rủi ro ở đây không có nghĩa là không có.
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

from check_style import cham
from check_text import DU_LIEU, cac_so, doc_tep, so_voi_goc, soat, tach_cau
from docx_reader import Docx, LoiTep, w
from inspect_docx import ky_tu, phan_cau_truc, thong_tin
from workspace import HOI, chup, hong

CAO, XEM, GHI = "CAO", "CẦN XEM", "GHI NHẬN"
CHUOI = 12  # số chữ liên tiếp trùng với nguồn thì báo
# Mã sót lại khi chép từ trợ lý AI. Người đọc nào cũng tìm ra bằng Ctrl+F.
MA_AI = (r"utm_source=(?:chatgpt\.com|openai|copilot\.com|perplexity)", r"oaicite|contentReference\[|oai_citation", r"\bciteturn\d|turn\d+(?:search|view|news)\d+",
         r"\[cite(?:_start|_end|: ?\d)", r"(?i)\bas an ai (?:language )?model\b|\blà (?:một )?(?:mô hình ngôn ngữ|trợ lý) AI\b",
         r"(?i)^(?:chắc chắn rồi|dĩ nhiên rồi|certainly)[!,.]|(?:dưới đây|sau đây) là (?:bản|phiên bản) (?:đã )?(?:viết lại|chỉnh sửa)|bạn có muốn (?:mình|tôi) (?:viết|sửa|làm) (?:thêm|tiếp)")
CHO_TRONG = r"(?i)\[(?:cần (?:bổ sung|kiểm tra|xác nhận)|điền|tên|họ tên|ngày|insert|your|todo|xxx?)[^\]]*\]|\bTODO\b|\blorem ipsum\b"
ANH_AI = {b"c2pa": "C2PA", b"trainedAlgorithmicMedia": "nhãn IPTC 'ảnh do AI tạo'", b"Stable Diffusion": "Stable Diffusion", b"Midjourney": "Midjourney"}
KHONG_PHAI_SO_LIEU = (r"(?im)\bS\d{2}\b|\b(?:tháng|ngày|quý|năm|mục|chương|hình|bảng|trang|bước|phần)\s+\d+(?:[./-]\d+)*|\b\d{1,2}/\d{1,2}(?:/\d{4})?\b"
                      r"|\[\d{1,3}\]|https?://\S+|\b\d{1,3}(?:\.\d{1,3}){3}\b|[\w-]+\.(?:csv|xlsx?|docx?|pdf|txt|md|pptx?)\b|^\W*\d{1,2}(?:\.\d{1,2})*\.?\s")
SO_CHU = {t: i for i, t in enumerate("hai ba bốn năm sáu bảy tám chín mười".split(), 2)}
DEM = re.compile(r"\b(" + "|".join(SO_CHU) + r"|\d{1,2}) (?:nhóm|loại|lỗi|mục|mẫu|bộ|thành phần|dấu|tiêu chí|rủi ro|bước|chức năng|công cụ|hạng mục|đầu việc|yêu cầu|phương án)\b", re.I)
COT_VIEC = r"(?i)(?:nội dung )?(?:nhiệm vụ|công việc|phần việc|đầu việc|phân công)\b"
TEN_LATIN = r"[A-Za-z][A-Za-z0-9]*(?:[-.][A-Za-z0-9]+)*"
CANH_BAO = """Trợ lý AI đã viết hoặc sửa tệp này. Người gửi, người nộp chịu trách nhiệm về nội dung.

- Kiểm tra lại số liệu, tên riêng, căn cứ và từng trích dẫn trước khi dùng. AI có thể sai mà câu văn vẫn trôi chảy.
- Script chỉ thấy dấu vết nằm trong tệp. Nó không thấy watermark thống kê trong câu chữ, SynthID trong ảnh, lịch sử phiên bản trên OneDrive, Google Docs, hay kết quả của máy dò AI.
- Nơi nhận có quy định về dùng AI thì khai báo theo quy định. Đừng gỡ dấu vết để che việc dùng AI: bị hỏi tới thì hậu quả nặng hơn nhiều so với khai báo từ đầu.
- Công cụ được cung cấp nguyên trạng theo giấy phép MIT, không kèm bảo đảm. Tác giả không chịu trách nhiệm về thiệt hại, mất dữ liệu, điểm số hay kỷ luật phát sinh khi dùng."""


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
    k, c, t = ky_tu(d), phan_cau_truc(d), thong_tin(d)
    if c["sua_doi_chua_duyet"] or c["chu_thich"]:
        r.append((CAO, f"Còn {c['sua_doi_chua_duyet']} chỗ theo dõi sửa đổi và {c['chu_thich']} chú thích, người nhận mở ra là thấy", "Duyệt hết trong Word rồi xóa chú thích"))
    if k["markdown"]:
        r.append((CAO, f"Còn ký hiệu Markdown (**, ##) ở đoạn {', '.join(map(str, k['markdown'][:8]))}", "Đổi thành định dạng Word"))
    rong = {a: b for a, b in k["ky_tu_an"].items() if "U+00A0" not in a}
    if rong:
        r.append((XEM, "Có ký tự ẩn: " + ", ".join(f"{a} {b['so_lan']} lần" for a, b in rong.items()), "Thường do dán từ web; clean_docx.py xóa loại rộng bằng không"))
    if c["run_co_nen"]:
        r.append((XEM, f"{len(c['run_co_nen'])} đoạn có chữ tô nền, dễ là phần dán từ web hoặc chỗ đánh dấu còn quên", "Xem lại, hoặc clean_docx.py --remove-shading"))
    phan = {n: d.chu(n) for n in sorted(d.ten) if re.fullmatch(r"word/(document|header\d*|footer\d*)\.xml", n)}
    chim = [n for n, b in phan.items() if re.search(rb"PowerPlusWaterMark|WordPictureWatermark|(?i:<[^<>]*=\"[^\"<>]*watermark)", b)]
    if n := bang_lech_luoi(phan.get("word/document.xml", b"").decode("utf-8", "replace")):
        r.append((XEM, f"{n} bảng có độ rộng ô không khớp lưới cột", "Đặt w:gridCol bằng đúng w:tcW, nếu không PDF có thể vẽ các cột rộng bằng nhau"))
    if m := dem_lech_bang(d):
        r.append((XEM, f"Số đếm trong câu khác số hàng của bảng: {'; '.join(m[:4])}", "Đếm lại rồi sửa câu hoặc bảng"))
    if m := bang_viec_lech(d):
        r.append((XEM, f"Bảng phân công nói khác thân bài: {'; '.join(m[:5])}", "Gọi đúng tên và số mà thân bài dùng. Việc chưa có trong thân bài thì viết thêm, hoặc bỏ khỏi bảng"))
    if muc_luc_trong(phan.get("word/document.xml", b"").decode("utf-8", "replace")):
        r.append((XEM, "Mục lục trong tệp Word còn trống", "Điền sẵn các dòng theo số trang của PDF, hoặc mở Word bấm Ctrl+A rồi F9 trước khi gửi"))
    if chim:
        r.append((XEM, f"Có hình chìm (watermark) trong {', '.join(chim)}", "Của mẫu hoặc của bên khác thì hỏi họ; của mình mà không cần nữa thì bỏ trong Word, thẻ Design"))
    lien = b" ".join(d.chu(n) for n in d.ten if n.endswith(".rels")).decode("utf-8", "replace")
    if m := sorted({x for x in re.findall(MA_AI[0], lien)}):
        r.append((CAO, f"Liên kết mang mã của trợ lý AI: {', '.join(m)}", "Mở từng liên kết, đọc nguồn thật, rồi dẫn lại bằng địa chỉ gốc"))
    anh = {}
    for n in d.ten:
        if n.startswith("word/media/"):
            b = d.zip.read(n)
            for dau, ten in ANH_AI.items():
                if dau in b:
                    anh.setdefault(ten, []).append(Path(n).name)
    for ten, tep in anh.items():
        r.append((XEM, f"{len(tep)} ảnh mang thông tin nguồn gốc {ten}: {', '.join(tep[:4])}", "Để nguyên và ghi nguồn ảnh. C2PA có cả ở ảnh chụp, nên không tự nó nói ảnh do AI tạo"))
    if t["cong_cu"]:
        r.append((GHI, f"Thông tin tệp ghi công cụ: {', '.join(t['cong_cu'])}", "Đúng thực tế thì để nguyên"))
    if t["co_ten_nguoi_tao"] or t["co_ten_nguoi_sua"]:
        r.append((GHI, "Thông tin tệp có tên người tạo hoặc người sửa", "Gửi ra ngoài thì xem lại bằng File, Info, Inspect Document"))
    d.zip.close()
    return r


def rui_ro_chu(doan, goc, nguon, tep_nguon_co):
    r, toan = [], "\n".join(t for _, t, *_ in doan)
    for mau in MA_AI:
        if m := re.findall(mau, toan, re.M):
            r.append((CAO, f"Còn câu hoặc mã của trợ lý AI trong bài: {str(m[0])[:60]!r} ({len(m)} chỗ)", "Xóa, và kiểm tra nguồn mà nó trỏ tới"))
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


def rui_ro_trinh_bay(kq, ws, notebook, mau, rieng=None):
    """Mỗi loại lỗi trình bày một dòng, kèm điểm trừ. Notebook tìm trong không gian làm việc nếu không chỉ rõ."""
    k = cham(kq, notebook or (sorted(Path(ws).rglob("*.ipynb")) if ws else []), mau, rieng)
    r = [(x["muc"], f"Trình bày, trừ {x['tru']}: {x['ten']}, {x['so']} chỗ. Ví dụ {x['vi_du'][0]}", x["sua"]) for x in k["loi"]]
    return r, f"Điểm trình bày: **{k['diem']}/100**, {'đạt' if k['dat'] else 'chưa đạt'} (cần {k['muc_dat']} và không còn lỗi CAO)." + (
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
    if re.search(r"(?im)^\W*(?:danh mục )?tài liệu tham khảo\W*$|^references$|\bdoi\.org/|\[\d{1,3}\]|\(\w[^()]{2,40}, (?:19|20)\d\d\)", toan):
        return [(CAO, "Bài có trích dẫn nhưng chưa kiểm tra có thật và đúng không", "Chạy document-parser rồi citation-verifier")]
    return []


def rui_ro_tep(b, ws):
    r, tw = [], b.get("watch")
    doi = dict(moi=[], sua=[], xoa=[])
    if tw and Path(tw["root"]).is_dir():
        nay = chup(Path(tw["root"]), Path(ws).resolve())
        doi = dict(moi=sorted(set(nay) - set(tw["files"])), sua=sorted(k for k in nay if k in tw["files"] and nay[k] != tw["files"][k]),
                   xoa=sorted(set(tw["files"]) - set(nay)))
    if doi["sua"] or doi["xoa"]:
        r.append((CAO, f"Tệp có sẵn của bạn đã đổi: sửa {len(doi['sua'])}, xóa hoặc đổi tên {len(doi['xoa'])}", "Xem danh sách ở mục 1. Không phải bạn làm thì lấy lại từ bản sao lưu"))
    for s in hong(b):
        r.append((XEM, f"{s['id']} ({s['origin']}): {s['note']}", "Bài viết chưa dùng tài liệu này. Gửi thẳng tệp nếu cần"))
    md = [k for k, v in b["answers"].items() if v["from"] == "default"]
    if md:
        r.append((XEM, f"{len(md)} điều trợ lý tự chọn vì bạn chưa trả lời", "Xem mục 4, sai thì báo để sửa"))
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
        them, diem = rui_ro_trinh_bay(kq, ws, notebook, mau, rieng)
        r += rui_ro_docx(kq) + them
    doi = None
    if b:
        them, doi = rui_ro_tep(b, ws)
        r += them
    r.sort(key=lambda x: (CAO, XEM, GHI).index(x[0]))
    o = lambda s: str(s).replace("|", "/").replace("\n", " ")
    md = [f"# Báo cáo thay đổi: {kq.name}", "", f"Còn **{sum(x[0] == CAO for x in r)} mục CAO**, {sum(x[0] == XEM for x in r)} mục cần xem.", "", *([diem, ""] if diem else []), "## 1. Tệp", ""]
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
               f"- Đoạn thay đổi: {sum(max(len(i), len(j)) for i, j in cap)}", ""]
        if cap:
            cat = lambda t: o(t if len(t) <= 220 else t[:220] + "...")
            md += ["| Trước | Sau |", "|---|---|"]
            md += [f"| {cat(' / '.join(i)) or '(thêm mới)'} | {cat(' / '.join(j)) or '(đã xóa)'} |" for i, j in cap[:60]]
            if len(cap) > 60:
                md.append(f"\nCòn {len(cap) - 60} chỗ nữa, so bằng Review, Compare trong Word.")
    else:
        md.append("Bài viết mới, không có bản gốc để so.")
    md += ["", "## 3. Rủi ro", ""]
    md += ["| Mức | Vấn đề | Nên làm |", "|---|---|---|", *(f"| {a} | {o(x)} | {o(y)} |" for a, x, y in r)] if r else ["Script không thấy gì bất thường."]
    md += ["", "## 4. Điều trợ lý tự chọn", ""]
    md += [f"- {HOI[k][0]} **Tự chọn:** {v['value']}" for k, v in b["answers"].items() if v["from"] == "default"] or ["Không có."] if b else ["Không dùng không gian làm việc nên không có bản ghi."]
    md += ["", "## 5. Cảnh báo và giới hạn trách nhiệm", "", CANH_BAO, ""]
    return "\n".join(md), r


def tin_nhan(r, ws, tep):
    """Phần cảnh báo để trợ lý dán vào câu trả lời, vì người dùng hay không mở báo cáo."""
    cao, khac = [x for x in r if x[0] == CAO], sum(x[0] == XEM for x in r)
    ra = [f"**Chưa phải bản cuối: còn {len(cao)} việc bạn cần xử lý trước khi gửi**"] if cao else ["**Script không thấy mục rủi ro cao.** Bạn vẫn nên đọc lại một lượt."]
    ra += [f"{i}. {vd}. *{lam}.*" for i, (_, vd, lam) in enumerate(cao, 1)]
    if khac:
        ra.append(f"\nCòn {khac} mục nên xem trong `{tep}`.")
    md = [(k, v) for k, v in json.loads((Path(ws) / "brief.json").read_text(encoding="utf-8"))["answers"].items() if v["from"] == "default"] if ws else []
    if md:
        ra += ["\n**Bạn chưa trả lời nên mình tự chọn,** sai chỗ nào thì nói để mình sửa:"] + [f"- {HOI[k][0]} **Tự chọn:** {v['value']}" for k, v in md]
    return "\n".join(ra + ["\n⚠️ AI đã viết hoặc sửa tệp này. Bạn kiểm tra số liệu, trích dẫn trước khi gửi; người gửi chịu trách nhiệm về nội dung."])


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
        print(f"Đã ghi {a.output}\n\n--- DÁN NGUYÊN VĂN PHẦN DƯỚI VÀO TIN NHẮN CHO NGƯỜI DÙNG ---\n")
        print(tin_nhan(r, a.workspace, a.output))
        print("\n--- HẾT PHẦN DÁN. Tin nhắn cuối thiếu phần trên thì chưa được gửi ---")
    else:
        print(md)
    sys.exit(1 if a.strict and any(x[0] == CAO for x in r) else 0)


if __name__ == "__main__":
    main()
