# Văn bản dài và tệp Word tạo từ đầu

## Chia trang trước khi viết

Một trang A4 cỡ 12, giãn dòng 1,15 chứa khoảng 450 đến 500 chữ tiếng Việt nếu toàn chữ; có bảng, hình, đề mục thì ít hơn. Người dùng nói số trang thì lập bảng chia trang trong `drafts/outline.md`:

| Cột | Ghi gì |
|---|---|
| Mục | Đề mục cụ thể, đọc lên biết nói gì |
| Trang | Số trang dự kiến; cộng lại bằng số trang được yêu cầu, tính cả bìa và mục lục |
| Dữ kiện | Số, bảng, hình sẽ dùng và mã nguồn (S01, S02) |

Mục nào không có dữ kiện thì bỏ, gộp, hoặc để `[cần bổ sung: ...]`. **Thiếu chất liệu thì giao bản ngắn hơn và nói rõ,** không kéo dài bằng câu chung chung, nhắc lại ý hay giãn dòng.

## Viết từng phần

- Viết từng chương vào một tệp trong `drafts/`, xong chương nào chạy `check_text.py` chương đó. Viết một lượt hai mươi trang thì nửa sau thường lặp và nhạt.
- Giữ một danh sách ngắn: thuật ngữ đã chọn, số đã nêu, ý đã nói. Chương sau mở danh sách này ra trước khi viết.
- Đừng để chương nào cũng cùng dàn ý, cùng câu mở, cùng câu chốt. Chương có số liệu thì dài, chương phụ thì ngắn.
- Bảng dùng để tra và so sánh. Lập luận thì viết thành đoạn.

## Tạo tệp Word

Dùng công cụ có sẵn: `python-docx`, `docx` của npm, hoặc `pandoc`. Yêu cầu tối thiểu:

- Đề mục dùng kiểu `Heading 1`, `Heading 2` có sẵn, không tô đậm bằng tay. Mục lục là trường TOC thật.
- Danh sách dùng kiểu danh sách, không gõ dấu `-` đầu dòng. Hàng đầu của bảng đặt lặp lại khi sang trang.
- Tên bảng, tên hình dùng kiểu `Caption`. Có số trang ở chân trang. Sang trang bằng ngắt trang, không bằng nhiều dòng trống.
- Đặt ngôn ngữ `vi-VN`, phông có đủ dấu tiếng Việt. Đừng để sót ký hiệu Markdown như `**`, `#`, `|`.
- Không điền tên tác giả giả. Để nguyên thông tin công cụ tạo tệp.

Sau đó chạy `format_docx.py`, `inspect_docx.py`, `render_pages.py`. Trường TOC chỉ có nội dung khi Word cập nhật; muốn thấy ngay trong PDF thì mở và cập nhật bằng LibreOffice, không được thì báo người dùng bấm Ctrl+A rồi F9.

## Xem bằng mắt

Đếm trang bằng tệp PDF đã đổi ra, không đoán từ số chữ. Mở **từng** trang, không chỉ ảnh ghép. Ghi vào báo cáo: đã xem trang nào, thấy lỗi gì, sửa mấy vòng.
