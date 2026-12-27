# Báo cáo và cảnh báo khi giao

Mỗi lần tạo, sửa hoặc xóa tệp đều phải giao kèm báo cáo. Người dùng cần biết đã đổi gì và còn vướng gì trước khi gửi cho người khác.

```bash
python3 scripts/change_report.py out.docx --original report.docx --workspace <ws> -o <ws>/output/change-report.md
```

Bài có tài liệu tham khảo thì chạy `citation-verifier` trước rồi thêm `--citations ..._verified.json`.

## Trong tin nhắn trả kết quả

Người dùng hay không mở báo cáo, nên cảnh báo phải nằm ngay trong tin nhắn. Script in sẵn một phần dưới dòng "DÁN NGUYÊN VĂN", gồm các mục CAO kèm cách xử lý, mặc định đã dùng và câu nhắc trách nhiệm. Dán đủ, rồi thêm: tệp nào được tạo, sửa, xóa. Mục nào báo nhầm thì vẫn dán và ghi vì sao nhầm.

Còn mục CAO thì không gọi là bản cuối, không nói "đã sẵn sàng để nộp".

## Script tìm gì

| Rủi ro | Mức | Vì sao đáng lo |
|---|---|---|
| Mã của trợ lý AI: `utm_source=chatgpt.com`, `oaicite`, `turn0search0`, câu "Chắc chắn rồi! Dưới đây là..." | CAO | Người đọc tìm ra ngay, và thường đi cùng nguồn chưa ai mở ra đọc |
| Trích dẫn chưa kiểm hoặc sai | CAO | AI hay ghép tên thật với bài không có thật |
| Con số không có trong bản gốc hay tài liệu | CAO | Có thể là số bịa |
| Trùng nguyên văn từ 12 chữ với tài liệu tham khảo | CAO | Dễ bị coi là đạo văn. Bài của chính người dùng thì bỏ qua |
| Mã tài liệu nội bộ S01, S02 còn trong bài | CAO | Người đọc không hiểu |
| Chỗ trống `[cần bổ sung]`, `TODO` | CAO | Gửi đi là lộ bài chưa xong |
| Tệp có sẵn bị sửa hoặc xóa | CAO | Có thể mất dữ liệu |
| Theo dõi sửa đổi, chú thích còn trong Word | CAO | Người nhận đọc được cả lời trao đổi nội bộ |
| Chữ màu xanh dương, chữ trong hình không phải màu đen, lời giải thích hoặc số thứ tự nằm trong hình | CAO | Bị trừ điểm nặng khi chấm trình bày |
| Căn lề, thụt dòng, ô bảng sai mẫu, bảng khác Table Grid, chữ nghiêng nhỏ, dồn ngoặc tròn, hình không từ notebook | CẦN XEM | Điểm trừ nhỏ, cộng dồn thì chưa đạt 90 |
| Câu nói "Bảng 3.1 gồm năm nhóm" mà bảng có 10 hàng | CẦN XEM | Người đọc kỹ thấy ngay, mất tin vào các số khác |
| Hình chìm, thông tin nguồn gốc ảnh (C2PA, IPTC), ký tự ẩn, chữ tô nền | CẦN XEM | Có thể của bên khác, hoặc sót khi dán |
| Tên người tạo, công cụ tạo tệp | GHI NHẬN | Liên quan tới thông tin cá nhân |

## Xử lý dấu vết

Mã rác, ký hiệu Markdown, câu chào của trợ lý thì xóa, vì đó là lỗi biên tập. Kèm theo mã rác thường là một nguồn chưa đọc, nên phải mở nguồn đó ra kiểm tra chứ không chỉ xóa mã.

Hình chìm của bên khác, thông tin C2PA trong ảnh, tác giả, lịch sử phiên bản thì để nguyên và khai báo. Skill không gỡ những thứ này, và không giúp che việc đã dùng AI.

## Điều báo cáo không thấy được

- Watermark thống kê trong câu chữ và SynthID trong ảnh: chỉ công cụ của hãng làm ra mới đọc được.
- Kết quả của Turnitin hay máy dò AI khác. Không đoán hộ, không hứa.
- Lịch sử trên OneDrive, Google Docs, máy chủ của trường.
- Trích dẫn có thật nhưng không ủng hộ câu dẫn nó.

Không có mục CAO nghĩa là script không thấy, không phải là an toàn.
