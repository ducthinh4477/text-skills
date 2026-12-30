#!/usr/bin/env python3
"""Sinh references/writing-behaviors.md từ tệp dữ liệu. Chạy lại sau khi sửa mục 'hanh_vi'."""
import json
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills/document-writer"
DICH = SKILL / "references/writing-behaviors.md"


def noi_dung():
    h = json.loads((SKILL / "data/behavior-and-structure.json").read_text(encoding="utf-8"))["hanh_vi"]
    ra = ["# Hành vi viết", "", "Tệp này do `tools/generate_docs.py` sinh ra từ `data/behavior-and-structure.json`, không sửa tay.", "",
          "Các hiệu ứng dưới đây là kết quả về phán đoán, trí nhớ và thiện cảm. Áp chúng vào văn viết là suy luận, chưa có thí nghiệm "
          "nào chứng minh. Vì vậy skill dùng chúng làm câu hỏi để soát bài, không dùng làm công thức giả giọng người.", ""]
    for loai, ten in (("giu", "Thói quen vô hại, nên giữ"), ("soat", "Thói quen làm bài yếu đi, thấy thì sửa")):
        ra += [f"## {ten}", ""]
        for m in h["muc"]:
            if m["xu_ly"] == loai:
                doi = f" [doi:{m['doi']}](https://doi.org/{m['doi']})" if m["doi"] else ""
                ra += [f"### {m['ma']}. {m['ten']} ({m['ten_goc']})", "", m["noi_dung"], "", f"- Áp dụng: {m['cach_lam']}",
                       f"- Độ chắc chắn: {m['do_chac']}", f"- Nguồn: {m['nguon']}.{doi}", ""]
    return "\n".join(ra)


if __name__ == "__main__":
    DICH.write_text(noi_dung(), encoding="utf-8")
    print("Đã ghi", DICH)
