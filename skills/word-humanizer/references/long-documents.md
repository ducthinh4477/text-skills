# Văn bản dài và tệp Word tạo từ đầu

## Chia trang trước khi viết

Một trang A4 cỡ 12, giãn dòng 1,15 chứa khoảng 450 đến 500 chữ tiếng Việt nếu toàn chữ; có bảng, hình, đề mục thì ít hơn. Người dùng nói số trang thì lập bảng chia trang trong `drafts/outline.md`:

| Cột | Ghi gì |
|---|---|
| Mục | Đề mục cụ thể, đọc lên biết nói gì |
| Trang | Số trang dự kiến; cộng lại bằng số trang được yêu cầu, tính cả bìa và mục lục |
| Dữ kiện | Số, bảng, hình sẽ dùng và mã nguồn (S01, S02) |

Mục nào không có dữ kiện thì bỏ, gộp, hoặc để `[cần bổ sung: ...]`. **Thiếu chất liệu thì giao bản ngắn hơn và nói rõ,** không kéo dài bằng câu chung chung, nhắc lại ý hay giãn dòng.

## Viết cho người nhận, không viết cho người làm

Lỗi hay gặp nhất của bài dài: trợ lý đọc nhiều tài liệu rồi kể lại hết những gì mình đọc. Trước khi viết, ghi vào `outline.md` ba dòng: người nhận quyết định gì, họ cần biết gì để quyết, họ không cần biết gì.

- **Quản lý, khách hàng, người không làm kỹ thuật:** gọi bằng tên việc, không gọi bằng tên tệp, tên hàm, tùy chọn lệnh. "Bước báo cáo rủi ro", không phải "`change_report.py --strict`". Thuật ngữ bắt buộc thì giải nghĩa ở lần đầu.
- Chi tiết kỹ thuật gom vào phụ lục ở cuối, phần chính chỉ nói nó có ý nghĩa gì với người nhận.
- Mỗi chương trả lời một câu hỏi người nhận sẽ hỏi: dùng được việc gì, sai thì sao, tốn gì, bắt đầu từ đâu. Có ví dụ thật thì kể một ví dụ, đừng liệt kê đủ mọi tính năng.
- Mỗi mục trong phần chính giữ ba tới năm con số người nhận dùng để quyết định, bảng số đầy đủ để phụ lục. Đọc liền một đoạn mười con số thì không ai nhớ số nào.
- Câu có số đếm ("năm nhóm lỗi", "bảy lần cập nhật") thì đếm lại trên bảng hoặc nguồn trước khi viết. Script chỉ bắt được khi câu nhắc tên bảng.
- Đề mục đọc riêng cũng hiểu: "Ba việc nên thử trước", không phải "Phân tích và đánh giá tổng quan".

## Bảng

Bảng dùng để tra số và so sánh nhiều thứ theo cùng tiêu chí. Khoảng một bảng cho hai trang là vừa. Ô nào cần tới hai câu mới nói hết thì chuyển thành đoạn văn. Bảng từ 5 cột trở lên thường khó đọc trên khổ đứng. `check_text.py` nhắc khi bảng chứa hơn 40% số chữ.

## Viết từng phần

- Viết từng chương vào một tệp trong `drafts/`, xong chương nào chạy `check_text.py` chương đó. Viết một lượt hai mươi trang thì nửa sau thường lặp và nhạt.
- Giữ một danh sách ngắn: thuật ngữ đã chọn, số đã nêu, ý đã nói. Chương sau mở danh sách này ra trước khi viết.
- Đừng để chương nào cũng cùng dàn ý, cùng câu mở, cùng câu chốt. Chương có số liệu thì dài, chương phụ thì ngắn.

## Tạo tệp Word

Dùng công cụ có sẵn: `python-docx`, `docx` của npm, hoặc `pandoc`. Yêu cầu tối thiểu:

- Đề mục dùng kiểu `Heading 1`, `Heading 2` có sẵn, không tô đậm bằng tay. Mục lục là trường TOC thật.
- Danh sách dùng kiểu danh sách, không gõ dấu đầu dòng bằng tay. Dấu là `-`, cấp nhỏ hơn là `+`, hoặc đánh số; cấm chấm tròn. Hàng đầu của bảng đặt lặp lại khi sang trang.
- Bảng tạo với kiểu `Table Grid` (python-docx: `doc.add_table(r, c, style="Table Grid")`), không tô nền, không đặt viền riêng.
- Căn lề, thụt đầu dòng, lùi danh sách, căn ô bảng để `format_docx.py` làm. Đừng tự đặt lại sau khi đã chạy.
- Không đặt màu chữ ở bất cứ đâu, kể cả bìa. Không dùng chữ nghiêng nhỏ cho lưu ý, nguồn, đầu trang.
- Hình vẽ bằng `templates/figures.ipynb`: chữ đen, khối và mũi tên có màu, không tiêu đề, không lời giải thích, không đánh số khối. Cách làm ở mục "Vẽ hình" trong `formatting.md`.
- Tên bảng, tên hình dùng kiểu `Caption`. Có số trang ở chân trang. Sang trang bằng ngắt trang, không bằng nhiều dòng trống.
- Độ rộng cột đặt ở **cả hai** nơi: `w:gridCol` trong `w:tblGrid` và `w:tcW` của từng ô (python-docx: `table.columns[i].width` và `cell.width`). Thiếu một nơi thì PDF vẽ các cột rộng bằng nhau.
- Trường số trang (`PAGE`, `NUMPAGES`) phải có phông, cỡ ngay trên run chứa trường, nếu không số sẽ to hơn chữ "Trang" bên cạnh.
- Đặt ngôn ngữ `vi-VN`, phông có đủ dấu tiếng Việt. Đừng để sót ký hiệu Markdown như `**`, `#`, `|`.
- Không điền tên tác giả giả. Để nguyên thông tin công cụ tạo tệp.

Sau đó **luôn** chạy `format_docx.py` với đủ mọi phần (bảng ngắn mới không bị cắt sang trang), rồi `check_style.py --strict`, `inspect_docx.py`, `render_pages.py`. Chưa đạt 90 điểm thì sửa tiếp, chưa giao.

Trường TOC chỉ có nội dung khi Word cập nhật, nên tệp mới tạo mở ra sẽ thấy trang mục lục trắng. Đổi PDF một lần để biết số trang từng đề mục, ghi sẵn các dòng đó vào phần kết quả của trường TOC (giữa `separate` và `end`), rồi đổi PDF lần nữa để kiểm. Tệp Word và PDF giao đi phải cùng một nội dung: PDF luôn được đổi ra từ đúng tệp Word cuối cùng.

## Xem bằng mắt

Đếm trang bằng tệp PDF đã đổi ra, không đoán từ số chữ. Mở **từng** trang, không chỉ ảnh ghép. Trong bài dài hay sót:

- Trang trống từ một phần ba trở lên vì bảng bị đẩy sang trang sau: đưa đoạn văn kế tiếp lên trước bảng.
- Số trang, tên bảng, đầu trang khác cỡ hoặc khác phông với chữ bên cạnh.
- Cột chữ dài và cột chữ ngắn rộng bằng nhau: cột dài phải rộng hơn.

Ghi vào báo cáo: đã xem trang nào, thấy lỗi gì, sửa mấy vòng.
