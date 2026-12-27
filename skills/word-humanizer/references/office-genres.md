# Các loại văn bản văn phòng

Dùng để kiểm bố cục, không phải khuôn bắt buộc. Cơ quan đã có mẫu thì theo mẫu.

| Loại | Mở đầu bằng | Phải có | Hay sai |
|---|---|---|---|
| Báo cáo công việc | Kết quả so với mục tiêu | Kỳ báo cáo, số liệu và nguồn, việc còn vướng, đề nghị | Kể quá trình trước, kết quả nằm trang cuối |
| Email công việc | Việc cần người nhận làm | Hạn trả lời, người phụ trách, tệp đính kèm có tên rõ | Một email nhiều việc, hạn "sớm nhất có thể" |
| Đề xuất, tờ trình | Xin duyệt cái gì, bao nhiêu | Lý do, phương án đã so sánh, chi phí, rủi ro | Chỉ có một phương án, chi phí chưa có nguồn |
| Biên bản họp | Thời gian, thành phần, chủ trì | Kết luận, ai làm, hạn nào; ý kiến khác nếu có | Chép lời từng người, thiếu người chịu trách nhiệm |
| Kế hoạch | Mục tiêu đo được | Mốc, người làm, nguồn lực, cách kiểm tra | Mục tiêu không đo được, mọi việc cùng một hạn |
| Quy trình, hướng dẫn | Khi nào dùng, ai dùng | Bước đánh số, kết quả của mỗi bước, xử lý khi lỗi | Gộp hai thao tác vào một bước, đổi tên nút giữa chừng |
| Tiểu luận, báo cáo môn học | Bài toán và dữ liệu thật | Cách làm, số đo, hạn chế, tài liệu tham khảo | Lý thuyết dài hơn phần tự làm |

## Bảng phân công nhiệm vụ

Hỏi trước bảng này để làm gì: kế hoạch thực hiện và thứ tự báo cáo, hay chia việc làm tệp, làm slide, thuyết trình. Hai loại viết khác nhau, nhầm là hỏng cả bảng.

1. **Mỗi dòng một việc,** bắt đầu bằng động từ. Không dồn nhiều việc vào một câu nối bằng dấu phẩy.
2. **Xếp theo thứ tự của bài:** việc nào phải có trước thì đứng trước, cả trong một người lẫn giữa các người.
3. **Việc nào cũng tìm được trong bài.** Dò từng dòng, ghi số mục. Không thấy mục nào thì hỏi người dùng, đừng tự viết thêm vào bài.
4. **Gọi đúng tên bài đã gọi.** Bài viết "9 tab" thì bảng không viết "9 trang chức năng". Không thêm chữ làm đổi nghĩa, như "định kỳ" cho việc chỉ chạy một lần.
5. **Giải thích thuật ngữ ngay trong câu,** không mở ngoặc: "kho Redis, nơi giữ tạm kết quả". Tên sản phẩm để nguyên, không dịch gượng.
6. **Không đổi tên cột, thêm cột, đổi thứ tự người** khi người dùng không yêu cầu. Thấy nên đổi thì đề xuất riêng.
7. Các dòng trong ô cùng cỡ chữ, và có gạch đầu dòng để không dính vào nhau khi xuống hàng.

| Trước | Sau | Lý do |
|---|---|---|
| Khảo sát, nhập liệu, làm sạch, vẽ biểu đồ | - Khảo sát 40 cửa hàng<br>- Nhập và làm sạch phiếu khảo sát<br>- Vẽ biểu đồ doanh thu theo quận | Bốn việc dính một câu, người nghe không biết đang nói tới việc nào |
| Xây dựng cache (Redis) | Lưu tạm kết quả tra cứu bằng Redis để trang mở nhanh hơn | Người đọc biết công cụ làm gì mà không cần ngoặc |
| Xử lý đơn hàng định kỳ | Nạp đơn hàng quý 3 vào cơ sở dữ liệu | Bài chỉ nạp một lần, "định kỳ" là sai |
| Quản lý quá trình bằng Git | Quản lý phiên bản mã nguồn bằng Git | "Quá trình" không nói rõ quản lý cái gì |

`change_report.py` báo tên riêng và con số có trong cột nhiệm vụ mà thân bài không có. Từ ngữ thường như "định kỳ" thì script không thấy, phải tự dò.

## Đề mục

Đọc riêng mục lục, người khác phải đoán được bài nói gì. Mục lục mà mục nào cũng cùng một nhịp thì trông như điền khuôn.

| Dấu hiệu | Ví dụ | Sửa |
|---|---|---|
| Cặp danh từ "A và B" lặp lại nhiều mục | "Khách hàng và thị trường", "Nhân sự và tổ chức" | "Khách hàng ở ba tỉnh mới", "Nhân sự" |
| Khuôn "Bước n: ..." cho mọi mục | "Bước 3: Khảo sát và phân tích" | "Khảo sát 40 cửa hàng", số bước đưa vào câu đầu |
| Liệt kê bằng dấu phẩy | "Doanh thu, Chi phí, Công nợ, Tồn kho" | "Bốn chỉ số tài chính quý 3" |
| Danh từ trừu tượng | "Các vấn đề liên quan" (chỉ có một vấn đề) | "Đơn hàng giao trễ" |

Đừng sửa cho đều. "Hạn chế", "Kết quả đạt được", "Chi phí và thời gian" vẫn là đề mục bình thường; một chữ "và" không phải lỗi. Đề mục trong văn bản hành chính, điều khoản hợp đồng thì giữ theo mẫu. Đổi đề mục xong phải cập nhật mục lục và các chỗ nhắc tới số mục.

## Tệp không phải Word

`check_text.py` đọc `.docx`, `.md`, `.txt`. `render_pages.py` xem được cả `.pptx`, `.xlsx`. Các script sửa định dạng chỉ dùng cho `.docx`.
