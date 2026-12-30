# Tuyên bố miễn trừ trách nhiệm

Tài liệu này nói rõ bộ skill làm gì, không làm gì, và phần việc nào thuộc về bạn. Đây không phải tư vấn pháp lý và không thêm điều kiện nào vào [giấy phép MIT](LICENSE).

## 1. Dự án cung cấp gì

Dự án cung cấp miễn phí hướng dẫn và mã nguồn để trợ lý AI do bạn chọn hỗ trợ viết, sửa và kiểm tra văn bản. Dự án không vận hành mô hình AI và không nhận văn bản của bạn.

Mẫu trình bày, tiêu chí chấm và gợi ý trong kho để tham khảo, không thay cho quy định của trường, cơ quan.

## 2. Phần của bạn

Bạn quyết định dùng, gửi, nộp hay công bố văn bản, nên bạn là người chịu trách nhiệm về bản cuối. Trước khi gửi, nên:

1. Đọc lại số liệu, tên riêng, căn cứ và mở từng nguồn được trích dẫn.
2. Xem danh sách việc nên làm mà trợ lý gửi kèm.
3. Công bố việc dùng AI nếu pháp luật hoặc nơi nhận yêu cầu. Báo cáo có sẵn câu mẫu để bạn sửa và dùng.

Chỉ đưa vào tài liệu và dữ liệu cá nhân mà bạn được phép dùng.

## 3. Dấu vết AI, watermark và thông tin nguồn gốc

Bộ skill sửa cách diễn đạt và trình bày. Nó không được làm ra để che việc dùng AI.

| Dấu vết | Cách xử lý |
|---|---|
| Nhãn AI, câu công bố dùng AI | Giữ nguyên |
| Watermark, hình chìm, thông tin C2PA và IPTC trong ảnh | Giữ nguyên |
| Tác giả, công cụ tạo tệp, thời gian sửa, số lần lưu | Giữ nguyên |
| Ký tự ẩn, mã và câu sót lại từ chatbot | Báo chỗ nào có. Chỉ bỏ khi bạn đã xem và yêu cầu, và ghi lại trong báo cáo |

Mỗi lần giao tệp, báo cáo liệt kê dấu vết tìm thấy, nằm ở đâu và nghĩa là gì.

**Giới hạn cần biết:**

- Viết lại câu có thể làm mất watermark thống kê nằm trong câu chữ. Công cụ không nhận ra được loại này nên không báo được.
- Không thấy dấu vết không có nghĩa là không có. Có dấu vết cũng không chứng minh được ai đã viết.
- Dự án không bảo đảm kết quả của bất kỳ công cụ dò AI nào.

## 4. Rủi ro có thể gặp

- **Nội dung sai:** AI có thể viết sai số liệu, tên người, căn cứ, trích dẫn mà câu văn vẫn trôi chảy.
- **Tệp hỏng hoặc mất:** script của dự án ghi ra tệp mới, nhưng trợ lý của bạn còn dùng công cụ khác. Hãy sao lưu trước.
- **Dữ liệu rời khỏi máy:** trợ lý AI gửi nội dung tới nhà cung cấp mô hình, có thể ở nước ngoài. `workspace.py add` tải các link bạn đưa, `citation-verifier` gửi nội dung trích dẫn tới dịch vụ tra cứu.
- **Không công bố việc dùng AI khi có yêu cầu:** có thể bị xử lý theo quy định của nơi nhận hoặc pháp luật.

## 5. Giới hạn trách nhiệm

Phần mềm được cung cấp nguyên trạng theo giấy phép MIT, không kèm bảo đảm. Trong phạm vi pháp luật cho phép, tác giả không chịu trách nhiệm về thiệt hại phát sinh từ:

- nội dung chưa được kiểm tra trước khi dùng;
- việc dùng trái pháp luật hoặc trái quy định của nơi nhận;
- mô hình AI, phần mềm và dịch vụ của bên thứ ba;
- việc mất hoặc hỏng tệp chưa được sao lưu.

Tuyên bố này không loại trừ trách nhiệm do lỗi cố ý, hay trách nhiệm mà pháp luật không cho phép loại trừ.

## 6. Quy định liên quan

Kiểm tra ngày 30/12/2026, phần lớn qua bản đăng lại. Khi cần dùng làm căn cứ, hãy đối chiếu với bản chính thức. Quy định đang có hiệu lực được ưu tiên hơn nội dung tóm tắt ở đây.

| Văn bản | Liên quan tới bạn khi nào |
|---|---|
| [Luật Trí tuệ nhân tạo 134/2025/QH15](https://hethongphapluat.com/luat-tri-tue-nhan-tao-2025.html) | Khoản 5 Điều 7 cấm tẩy xóa, làm sai lệch nhãn, cảnh báo bắt buộc. Khoản 3 Điều 11: bên triển khai thông báo khi đưa ra công cộng nội dung AI, gồm cả văn bản, dễ gây nhầm lẫn về sự kiện, nhân vật. Dùng cho mục đích cá nhân, phi thương mại không thuộc khái niệm bên triển khai (khoản 5 Điều 3) |
| [Nghị định 142/2026/NĐ-CP](http://www.tracuuphapluat.net/2026/09/nghi-inh-so-1422026n-cp-ngay-3042026.html) | Điều 17, 18: cách đánh dấu, thông báo, gắn nhãn và các trường hợp không phải gắn nhãn |
| [Thông tư 49/2026/TT-BGDĐT](https://hvctcand.bocongan.gov.vn/thong-tu-49-2026-tt-bgddt-quy-dinh-ung-dung-cong-nghe-trong-giao-duc-dai-hoc-giao-duc-nghe-nghiep-8758) | Bài nộp ở bậc đại học, giáo dục nghề nghiệp. Điều 10: không công bố hoặc công bố không đầy đủ việc dùng AI khi có yêu cầu là vi phạm liêm chính học thuật |
| [Luật Sở hữu trí tuệ, hợp nhất 2026](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/12/184-vbhn-vpqh.signed.pdf) | Dùng tài liệu, ảnh của người khác. Khoản 6 Điều 28: cố ý xóa thông tin quản lý quyền khi biết việc đó tạo điều kiện hoặc che giấu xâm phạm quyền tác giả |
| [Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025.html) | Văn bản có dữ liệu của người khác. Điều 20: dùng nền tảng ở nước ngoài để xử lý dữ liệu cá nhân thu thập tại Việt Nam là chuyển dữ liệu xuyên biên giới |
| [Bộ luật Dân sự 2015](https://hethongphapluat.com/bo-luat-dan-su-2015.html) | Điều 405, 406: giới hạn của điều khoản miễn trách nhiệm soạn sẵn. Điều 584, 585: căn cứ và nguyên tắc bồi thường |

Thấy chỗ sai hoặc quy định đã thay đổi, hãy [mở issue](https://github.com/ducthinh4477/text-skills/issues).
