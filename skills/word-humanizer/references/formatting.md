# Trình bày

Hỏi cơ quan, khoa hoặc giảng viên bản quy định đang áp dụng trước. Không có thì giữ định dạng của tệp, hoặc chọn một mẫu trong [profiles/](../profiles/README.md). Đừng trộn hai mẫu.

## Sửa đúng phạm vi

Người dùng nói "không đụng lề", "cỡ chữ chương giữ nguyên" thì chỉ mở đúng phần được sửa:

```bash
python3 scripts/format_docx.py essay.docx -o out.docx --profile university/general --scope headings-2,captions,table-rows
```

`--dry-run` liệt kê trước khi ghi. Chuẩn hóa vừa đủ: tệp đã dùng được mà lệch nửa cỡ chữ ở một bảng thì không cần sửa cho bằng hết.

## Xem bằng mắt

Đúng số trong XML chưa chắc nhìn ổn. Trước khi giao, đổi ra ảnh và mở từng ảnh:

```bash
python3 scripts/render_pages.py out.docx -o pages/
```

1. Mở `contact-sheet-*.png` để tìm trang trống, hình to nhỏ lệch nhau, đề mục rơi cuối trang.
2. Mở `page-NNN.png` của trang script nhắc tới và trang có bảng, bìa, mục lục.
3. Sửa trong `.docx`, chụp lại, xem lại đúng trang đó. Lặp tới khi không còn chỗ vướng, thường hai, ba vòng.

| Nhìn thấy | Thường do | Cách sửa |
|---|---|---|
| Bảng bị cắt sang trang sau | Thiếu "giữ cùng trang" | `--scope table-rows`; bảng vẫn dài quá thì giảm cỡ chữ bảng 0,5 đến 1 pt, không xuống dưới 10 |
| Nửa trang trống | Hình hoặc bảng lớn bị đẩy sang trang sau | Thu hình, hoặc đưa đoạn chữ phía sau lên trước hình |
| Đề mục nằm cuối trang | Kiểu đề mục mất "Keep with next" | Bật lại trong kiểu Heading |
| Số trang mục lục sai | Mục lục chưa cập nhật | Trong Word: Ctrl+A rồi F9 |
| Chữ thành ô vuông | Máy đổi PDF thiếu phông | Xuất PDF từ Word để xem, tệp gốc có thể vẫn đúng |

LibreOffice ngắt trang gần giống Word, không giống hẳn. Cần số trang chính xác thì xuất PDF từ Word rồi đưa tệp PDF vào `render_pages.py`.

## Danh sách

- Dùng `-` cho cấp 1 và `+` cho cấp 2, không dùng chấm tròn.
- Các bước có thứ tự thì đánh số.
- Viết hoa chữ đầu. Dấu câu cuối dòng thống nhất trong cả bài: hoặc có hết, hoặc không có.
- Danh sách dài liên tục khó đọc. Các ý có quan hệ với nhau thì viết thành đoạn.

## Hình và bảng

- Mỗi hình, bảng được nhắc trong phần chữ, và đứng gần chỗ nhắc.
- Đánh số theo chương: Hình 2.1, Bảng 2.1.
- Khối trong sơ đồ ghi tên ngắn, giải thích để ở phần chữ.
- Bảng không tô nền, có viền mảnh, hàng đầu in đậm và lặp lại khi sang trang.
- Cột số căn phải hoặc căn theo dấu thập phân thì dễ so hơn. Khoa yêu cầu căn giữa thì theo khoa.
- Số trong phần chữ, bảng và hình phải khớp nhau, cùng cách viết dấu thập phân.

## Nhắc tới chương, mục khác

Tham chiếu chéo như "(mục 2.10)" là bình thường trong bài dài. Chỉ bỏ khi nó thay cho lời giải thích. "Như Chương 3 cho thấy" thì nên nói luôn Chương 3 cho thấy điều gì.
