#!/usr/bin/env python3
"""Liệt kê dấu vết có trong tệp: nhãn AI, thông tin nguồn gốc ảnh, hình chìm, ký tự ẩn, mã và câu sót lại từ chatbot.

  python3 list_traces.py report.docx
  python3 list_traces.py out.docx --original report.docx    # thêm: dấu vết nào có ở bản gốc mà bản mới không còn

Chỉ đọc, không gỡ gì. Có dấu vết không chứng minh được ai viết bài; không thấy cũng không có nghĩa là không có.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from check_text import doc_tep
from docx_reader import Docx, LoiTep
from inspect_docx import AN, thong_tin

TEN_AI = r"(?:ChatGPT|OpenAI|Claude|Gemini|Copilot|Grok|DeepSeek)"
NHAN_AI = rf"(?i)\bAI[-_ ]?(?:generated|label|assisted)\b|generated (?:by|with) AI\b|trainedAlgorithmicMedia|\bc2pa\b|(?:do|bởi|bằng) (?:AI|trí tuệ nhân tạo)\b|\b{TEN_AI}\b"
CONG_BO = (rf"(?i)(?:có sử dụng|có dùng|với sự hỗ trợ của|(?:tạo|viết|soạn|soạn thảo|chỉnh sửa)(?: ra)? (?:bởi|bằng)) (?:công cụ )?(?:AI|trí tuệ nhân tạo|{TEN_AI})\b"
           r"|(?:nội dung|văn bản|hình ảnh|ảnh|tài liệu)(?: này)?(?: được)? do (?:AI|trí tuệ nhân tạo) (?:tạo|viết|sinh)|\bAI[- ]generated\b|generated (?:by|with) AI\b")
MA_LINK = r"utm_source=(?:chatgpt\.com|openai|copilot\.com|perplexity)"
MA_CHAT = (r"oaicite|contentReference\[|oai_citation", r"\bciteturn\d|turn\d+(?:search|view|news)\d+", r"\[cite(?:_start|_end|: ?\d)")
CAU_CHAT = (r"(?i)\bas an ai (?:language )?model\b|\blà (?:một )?(?:mô hình ngôn ngữ|trợ lý) AI\b",
            r"(?i)^(?:chắc chắn rồi|dĩ nhiên rồi|certainly)[!,.]|(?:dưới đây|sau đây) là (?:bản|phiên bản) (?:đã )?(?:viết lại|chỉnh sửa)|bạn có muốn (?:mình|tôi) (?:viết|sửa|làm) (?:thêm|tiếp)")
ANH = {b"c2pa": "C2PA", b"trainedAlgorithmicMedia": "nhãn IPTC 'ảnh do AI tạo'", b"Stable Diffusion": "Stable Diffusion", b"Midjourney": "Midjourney"}
AN_THEM = {**{c: t for c, t in AN.items() if c != "\u00a0"}, **{chr(i): "thẻ ẩn Unicode U+E0000 trở lên" for i in range(0xE0000, 0xE0080)}}

# loại: (ý nghĩa, lời nhắc)
LOAI = {
    "cong_bo": ("Câu công bố việc dùng AI", "Người đọc biết bài có AI tham gia", "Giữ lại, và xem đã đúng với việc bạn làm chưa"),
    "nhan": ("Nhãn hoặc tên công cụ AI trong thông tin tệp", "Phần mềm đọc được nhãn này dù mở Word không thấy", "Giữ lại. Có nơi bắt buộc giữ nhãn"),
    "anh": ("Thông tin nguồn gốc trong ảnh", "Cho biết ảnh do máy ảnh, phần mềm hay AI tạo. C2PA có cả ở ảnh chụp thật", "Giữ lại và ghi nguồn ảnh"),
    "hinh_chim": ("Hình chìm", "Thường là của mẫu, cơ quan hoặc chủ tài liệu", "Của người khác thì hỏi họ trước khi bỏ"),
    "ky_tu_an": ("Ký tự ẩn", "Thường do dán từ web hoặc PDF, đôi khi là dấu đánh dấu nguồn. Có thể làm hỏng tìm kiếm trong Word", "Để yên vẫn dùng được. Muốn bỏ thì nói, việc bỏ sẽ được ghi lại"),
    "ma_chat": ("Mã sót lại từ chatbot", "Người đọc tìm ra bằng Ctrl+F. Nguồn đi kèm thường chưa ai mở ra đọc", "Mở nguồn ra đọc rồi dẫn lại bằng địa chỉ gốc"),
    "cau_chat": ("Câu trò chuyện của chatbot", "Không thuộc nội dung văn bản", "Đọc lại đoạn đó, bỏ nếu không phải ý của bạn"),
    "cong_cu": ("Tên phần mềm tạo tệp", "Phần mềm hoặc thư viện đã ghi tệp, không cho biết ai viết", "Để nguyên"),
    "ten_nguoi": ("Tên người tạo hoặc người sửa", "Người nhận xem được trong File, Info", "Gửi ra ngoài thì xem tên này có đúng ý bạn không"),
}
KHONG_THAY = ("Watermark thống kê trong câu chữ và SynthID trong ảnh: chỉ công cụ của hãng làm ra mới đọc được. Viết lại câu có thể làm mất loại này mà không ai biết.",
              "Lịch sử phiên bản trên OneDrive, Google Docs, hệ thống của nơi nhận.",
              "Kết quả của công cụ dò AI. Công cụ này không đoán hộ.")


def tim(tep):
    """[{loai, ten, so, vi_tri, y_nghia, nhac}], theo thứ tự trong LOAI."""
    tep, thay = Path(tep), {}

    def ghi(loai, so, cho):
        m = thay.setdefault(loai, [0, []])
        m[0] += so
        m[1] += [cho] if cho not in m[1] else []

    for i, t, *_ in doc_tep(tep, tho=True):
        o = f"đoạn {i}"
        for loai, mau in (("cong_bo", (CONG_BO,)), ("ma_chat", (MA_LINK, *MA_CHAT)), ("cau_chat", CAU_CHAT)):
            if n := sum(len(re.findall(x, t)) for x in mau):
                ghi(loai, n, o)
        for c in set(t) & set(AN_THEM):
            ghi("ky_tu_an", t.count(c), f"{o} ({AN_THEM[c].split()[0] if c < chr(0xE0000) else 'thẻ ẩn'})")
    if tep.suffix.lower() == ".docx":
        d = Docx(tep)
        for n in sorted(d.ten):
            if n.startswith("word/media/"):
                b = d.zip.read(n)
                for dau, ten in ANH.items():
                    if dau in b:
                        ghi("anh", 1, f"{Path(n).name}: {ten}")
            elif re.fullmatch(r"word/(?:document|header\d*|footer\d*|footnotes|endnotes)\.xml", n):
                b = d.chu(n)
                if k := len(re.findall(rb"PowerPlusWaterMark|WordPictureWatermark|(?i:<[^<>]*=\"[^\"<>]*watermark)", b)):
                    ghi("hinh_chim", k, Path(n).stem)
                if n != "word/document.xml":
                    chu = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)", b.decode("utf-8", "replace")))
                    for loai, so in (("cong_bo", len(re.findall(CONG_BO, chu))), ("ky_tu_an", sum(chu.count(c) for c in AN_THEM))):
                        if so:
                            ghi(loai, so, Path(n).stem)
            elif re.fullmatch(r"docProps/\w+\.xml|customXml/item\d+\.xml", n):
                b = d.chu(n).decode("utf-8", "replace")
                if "officeDocument/2006/bibliography" not in b and re.search(NHAN_AI, b):  # danh mục trích dẫn của Word không phải nhãn
                    ghi("nhan", 1, n)
            elif n.endswith(".rels") and (k := len(re.findall(MA_LINK, d.chu(n).decode("utf-8", "replace")))):
                ghi("ma_chat", k, "địa chỉ liên kết")
        t = thong_tin(d)
        if t["cong_cu"]:
            ghi("cong_cu", 1, ", ".join(t["cong_cu"]))
        if t["co_ten_nguoi_tao"] or t["co_ten_nguoi_sua"]:
            ghi("ten_nguoi", 1, "File, Info")
        d.zip.close()
    return [dict(loai=k, ten=ten, so=thay[k][0], vi_tri=thay[k][1], y_nghia=y, nhac=nh) for k, (ten, y, nh) in LOAI.items() if k in thay]


def mat(goc, moi):
    """Dấu vết có ở bản gốc mà bản mới ít hơn."""
    nay = {x["loai"]: x["so"] for x in moi}
    return [f"{x['ten']}: {x['so']} thành {nay.get(x['loai'], 0)}" for x in goc if nay.get(x["loai"], 0) < x["so"]]


def cho(x, toi_da=5):
    return ", ".join(x["vi_tri"][:toi_da]) + (f" và {len(x['vi_tri']) - toi_da} chỗ khác" if len(x["vi_tri"]) > toi_da else "")


def bang(ds, da_mat=()):
    o = lambda s: str(s).replace("|", "/").replace("\n", " ")
    md = ["| Dấu vết | Số chỗ | Ở đâu | Nghĩa là gì | Gợi ý |", "|---|---|---|---|---|",
          *(f"| {x['ten']} | {x['so']} | {o(cho(x))} | {x['y_nghia']} | {x['nhac']} |" for x in ds)] if ds else ["Không thấy dấu vết nào thuộc các loại công cụ đọc được."]
    if da_mat:
        md += ["", "Có ở bản gốc, bản này không còn hoặc ít hơn:", "", *(f"- {x}" for x in da_mat)]
    return "\n".join(md + ["", "Công cụ không thấy được:", "", *(f"- {x}" for x in KHONG_THAY)])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep", type=Path)
    p.add_argument("--original", type=Path)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        ds = tim(a.tep)
        da_mat = mat(tim(a.original), ds) if a.original else []
    except (LoiTep, OSError, ValueError) as e:
        sys.exit(f"Lỗi: {e}")
    print(json.dumps(dict(dau_vet=ds, khong_con=da_mat), ensure_ascii=False, indent=2) if a.json else bang(ds, da_mat))


if __name__ == "__main__":
    main()
