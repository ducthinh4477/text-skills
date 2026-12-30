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

## Văn bản hành chính theo Nghị định 30/2020/NĐ-CP

Áp cho văn bản của cơ quan nhà nước. Doanh nghiệp, trường học có mẫu riêng thì theo mẫu riêng. Mẫu `office/government` lo lề, phông, cỡ chữ, thụt dòng, giãn dòng. Phần dưới đây máy không kiểm được, đọc và đối chiếu bằng mắt:

| Thành phần | Quy định ở Phụ lục I |
|---|---|
| Quốc hiệu, Tiêu ngữ | Bên phải trang đầu. Quốc hiệu in hoa, đậm, cỡ 12 đến 13. Tiêu ngữ in thường, đậm, cỡ 13 đến 14, có gạch nối và đường kẻ dài bằng dòng chữ |
| Tên cơ quan | Bên trái. Cơ quan chủ quản in hoa, không đậm; cơ quan ban hành in hoa, đậm, đường kẻ bằng 1/3 đến 1/2 dòng chữ. Cỡ 12 đến 13 |
| Số, ký hiệu | `Số: 08/BC-SKH`, cỡ 13. Số nhỏ hơn 10 thêm số 0 đằng trước, giữa các nhóm chữ viết tắt là gạch nối không cách |
| Địa danh, ngày tháng | Chữ nghiêng, cỡ 13 đến 14. Ngày nhỏ hơn 10 và tháng 1, 2 thêm số 0 |
| Tên loại, trích yếu | Giữa trang, đậm, cỡ 13 đến 14; tên loại in hoa. Công văn không có tên loại, ghi `V/v ...` dưới số ký hiệu, cỡ 12 đến 13, không đậm |
| Căn cứ | Chữ nghiêng, mỗi căn cứ một dòng, cuối dòng dấu chấm phẩy, dòng cuối dấu chấm |
| Phần, chương, mục | Số thứ tự và tiêu đề ở hai dòng, căn giữa, đậm. Phần, chương dùng số La Mã |
| Điều, khoản, điểm | `Điều 1.` đậm, lùi đầu dòng 1 hoặc 1,27 cm; khoản `1.`; điểm `a)`, có cả `đ)` |
| Chữ ký | Quyền hạn, chức vụ in hoa, đậm; họ tên in thường, đậm, không ghi học hàm, học vị trừ đơn vị được phép |
| Nơi nhận | Sát lề trái, ngang hàng chức vụ người ký. Chữ "Nơi nhận" nghiêng, đậm, cỡ 12; danh sách cỡ 11, gạch đầu dòng, dòng cuối là `Lưu: VT, ...` |
| Số trang | Giữa lề trên, cỡ 13 đến 14, không hiện ở trang đầu |

Số văn bản, căn cứ, người ký là dữ liệu của người dùng: thiếu thì ghi `[cần bổ sung: ...]`, không tự đặt.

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

`check_text.py`, `list_traces.py`, `change_report.py` đọc `.docx`, `.md`, `.tex`, `.txt`. `render_pages.py` xem được cả `.pptx`, `.xlsx`. Các script sửa định dạng chỉ dùng cho `.docx`.

Với `.md` và `.tex`, script chỉ soát lời văn. Khối mã, phần khai báo đầu tệp, ghi chú ẩn, công thức không tính vào số chữ; chạy với `--original` thì phần nào trong đó bị đổi sẽ được nêu tên. Lệnh LaTeX tự đặt bằng `\newcommand` bị bỏ qua, nên chữ nằm trong định nghĩa lệnh phải tự đọc.

Người dùng đưa `.md` mà cần Word: đổi bằng `pandoc report.md -o report.docx` hoặc tự tạo tệp Word, rồi chạy `format_docx.py` và xem trang như thường. Bản `pandoc` tạo ra có đề mục xanh, chấm tròn, bảng thiếu viền; `format_docx.py` sửa được cả ba.
