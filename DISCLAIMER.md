# Cảnh báo và giới hạn trách nhiệm

Đọc trước khi cài. Dùng các skill này nghĩa là bạn chấp nhận những điều dưới đây.

## Rủi ro bạn cần biết

- **Trợ lý AI có thể sửa hoặc xóa nhầm tệp.** Các script trong kho chỉ ghi ra tệp mới và từ chối ghi đè tệp gốc, nhưng trợ lý của bạn còn dùng công cụ khác mà kho này không kiểm soát. Hãy sao lưu trước.
- **Nội dung có thể sai.** Số liệu, tên người, căn cứ pháp lý, trích dẫn do AI viết phải được kiểm tra lại.
- **Tệp có thể còn dấu vết:** thông tin tác giả, mã của trợ lý AI, ký tự ẩn, hình chìm, thông tin nguồn gốc trong ảnh. `change_report.py` tìm một phần, không tìm được tất cả.
- **Người khác có thể nhận ra bài có dùng AI.** Kho này không hứa qua được bất kỳ máy dò nào, và không giúp che việc dùng AI.
- **Dữ liệu có thể rời khỏi máy bạn.** Trợ lý AI gửi nội dung tới nhà cung cấp mô hình. `workspace.py add` tải các link bạn đưa, `citation-verifier` gửi nội dung trích dẫn tới dịch vụ tra cứu. Đừng đưa vào tài liệu mật hoặc dữ liệu cá nhân của người khác khi chưa được phép.

## Trách nhiệm

- Bạn chịu trách nhiệm về văn bản bạn gửi, nộp hoặc công bố, và về việc tuân theo quy định của trường, cơ quan, pháp luật.
- Phần mềm được cung cấp nguyên trạng theo [giấy phép MIT](LICENSE), không kèm bảo đảm nào. Trong phạm vi pháp luật cho phép, tác giả không chịu trách nhiệm về thiệt hại phát sinh khi dùng, gồm mất dữ liệu, điểm số, kỷ luật, tranh chấp bản quyền.
- Mẫu trình bày, rubric và gợi ý trong kho không phải tư vấn pháp lý hay quy định chính thức của nơi nào.

## Trước khi gửi bài đi

1. Đọc `change-report.md`, xử lý hết các mục CAO.
2. Tự mở từng nguồn được trích dẫn.
3. Mở tệp bằng Word và xem lại từng trang.
4. Khai báo việc dùng AI nếu nơi nhận yêu cầu.
