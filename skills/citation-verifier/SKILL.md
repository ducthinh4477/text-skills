---
name: citation-verifier
description: Đối chiếu tài liệu tham khảo của báo cáo, tiểu luận, bài báo với CrossRef, DataCite, doi.org và arXiv để tìm trích dẫn sai tác giả, sai năm, DOI trỏ nhầm bài hoặc không tồn tại. Dùng khi cần kiểm tra danh mục tham khảo có thật và đúng không.
license: MIT
compatibility: Python 3.9 trở lên và kết nối mạng tới CrossRef, DataCite, doi.org, arXiv. Môi trường chặn mạng thì chỉ tra tay được.
---

# Đối chiếu tài liệu tham khảo

```bash
python3 scripts/verify_citations.py essay_references.json -o output.json
python3 scripts/verify_citations.py references.bib -o output.json
```

Đầu vào là tệp `_references.json` do `document-parser` tạo, hoặc tệp `.bib`; với `.bib`, mã mục trong kết quả là khóa trích dẫn như `nguyen2020`. Script gửi nội dung từng trích dẫn tới các dịch vụ tra cứu; tài liệu chưa công bố hoặc cần giữ kín thì hỏi người dùng trước. arXiv yêu cầu cách nhau 3 giây mỗi lần tra, nên danh mục dài sẽ mất vài phút.

## Đọc kết quả

| Trạng thái | Nghĩa | Làm tiếp |
|---|---|---|
| `VERIFIED_VALID` | Tiêu đề khớp, tác giả hoặc năm khớp | Xong |
| `PARTIALLY_INACCURATE` | Có bản ghi nhưng lệch, hoặc mã trỏ sang bài khác | Xem `matched_title` rồi sửa trích dẫn |
| `ID_NOT_FOUND` | DOI hoặc mã arXiv không tồn tại | Tra tay: có thể chỉ gõ nhầm một ký tự |
| `LINK_ALIVE` | Liên kết mở được, chưa đối chiếu nội dung | Mở trang, xem có đúng tài liệu không |
| `NEEDS_MANUAL_SEARCH` | Không khớp tự động, hoặc dịch vụ lỗi | Tra tay |
| `UNVERIFIABLE` | Quá ít thông tin | Hỏi người viết |

**Không gọi một trích dẫn là bịa chỉ dựa vào script.** CrossRef không có nhiều sách, tài liệu tiếng Việt, tài liệu phần mềm và một số tạp chí.

## Tra tay

Tra trên Google Scholar, trang nhà xuất bản hoặc thư viện, rồi ghi lại:

```json
{"13": {"status": "VERIFIED_VALID", "evidence": "Trang nhà xuất bản, xem ngày 27/12/2026: https://..."}}
```

```bash
python3 scripts/verify_citations.py essay_references.json --manual manual-checks.json
```

Mục thiếu `evidence` bị bỏ qua. "Bài này nổi tiếng" không phải bằng chứng.

## Báo cáo

Lấy số từ tệp kết quả, không ghi theo trí nhớ. Nêu riêng số mục khớp tự động, số mục tra tay và số mục chưa tra được. Một trích dẫn có thật vẫn có thể không ủng hộ câu dẫn nó; muốn biết thì phải đọc tài liệu.
