# Công cụ dòng lệnh

Các script chạy được độc lập, không cần trợ lý AI. Script ghi kết quả ra tệp mới, không sửa tệp gốc. Thêm `--help` để xem cách dùng từng lệnh.

| Script | Chức năng |
|---|---|
| `check_text.py` | Soát từ ngữ, nhịp câu, so số liệu với bản gốc |
| `inspect_docx.py` | Soát cấu trúc và định dạng Word |
| `clean_docx.py` | Xóa ký tự ẩn, nền dán từ web |
| `format_docx.py` | Chuẩn hóa lề, phông, đề mục, bảng, danh sách theo mẫu |
| `check_style.py` | Chấm trình bày |
| `render_pages.py` | Đổi ra PDF và ảnh từng trang |
| `change_report.py` | Báo cáo thay đổi và rủi ro |
| `workspace.py` | Tạo thư mục làm việc, ghi tài liệu đã nhận và câu trả lời của người dùng |
| `evaluation.py` | Quản lý luật chấm và tình huống thử |

```bash
cd skills/word-humanizer
python3 scripts/format_docx.py report.docx -o report-formatted.docx --profile office/general
python3 scripts/check_style.py report-formatted.docx --profile office/general
```
