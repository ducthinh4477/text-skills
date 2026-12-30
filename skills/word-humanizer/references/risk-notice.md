# Giao văn bản kèm lời nhắc

Mỗi lần tạo, sửa hoặc xóa tệp đều kết thúc bằng một văn bản dùng được và một báo cáo ngắn. Người dùng cần biết văn bản ở đâu, đã đổi gì và nên làm gì tiếp trước khi gửi cho người khác.

```bash
python3 scripts/change_report.py out.docx --original report.docx --workspace <ws> -o <ws>/output/change-report.md
```

Bài có tài liệu tham khảo thì chạy `citation-verifier` trước rồi thêm `--citations ..._verified.json`.

## Trong tin nhắn trả kết quả

Người dùng hay không mở báo cáo, nên lời nhắc nằm ngay trong tin nhắn. Script in sẵn dưới dòng "ĐƯA NGUYÊN VĂN": tệp kết quả, việc nên làm kèm cách làm, dấu vết trong tệp, điều đã tự chọn và câu công bố dùng AI viết sẵn. Đưa đủ, rồi thêm tệp nào được tạo, sửa, xóa. Mục nào báo nhầm thì ghi vì sao nhầm.

Cách nói:

- **Văn bản trước, lời nhắc sau.** Không mở đầu bằng cảnh báo.
- **Mỗi việc kèm cách làm.** "Còn 1 chỗ trống ở mục 3, điền tên người phụ trách" chứ không phải "Văn bản có rủi ro cao".
- **Nhắc một lần.** Không bắt xác nhận, không giữ văn bản lại để chờ, không lặp ở các lượt sau.
- **Nói thật.** Còn mục CAO thì nói còn mấy việc, đừng nói "đã sẵn sàng để nộp".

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

Trong báo cáo và tin nhắn, ba mức này hiện ra với người dùng là "Nên làm trước khi gửi", "Nên xem lại", "Để bạn biết".

## Dấu vết trong tệp

`list_traces.py` liệt kê dấu vết, chỗ nằm, ý nghĩa và gợi ý. `change_report.py` gọi sẵn script này và so với bản gốc.

| Dấu vết | Trợ lý làm gì |
|---|---|
| Nhãn AI, câu công bố dùng AI | Giữ nguyên, cho người dùng biết |
| Watermark, hình chìm, C2PA, IPTC trong ảnh | Giữ nguyên, cho người dùng biết |
| Tác giả, công cụ tạo tệp, thời gian sửa, số lần lưu, rsid | Giữ nguyên |
| Ký tự ẩn | Báo chỗ. Người dùng đã xem và muốn bỏ thì `clean_docx.py --hidden-chars` |
| Mã và câu sót lại từ chatbot | Báo chỗ. Người dùng muốn bỏ thì mở nguồn đi kèm ra đọc trước, rồi mới sửa |

Bài do trợ lý viết mới thì đừng để lọt mã và câu của chatbot ngay từ đầu. Mọi thứ đã bỏ đều hiện trong báo cáo, mục 2 và mục 4.

Người dùng muốn gỡ dấu vết để giấu việc dùng AI: nói một câu là skill không làm việc đó, đưa câu công bố viết sẵn, rồi làm tiếp các phần khác. Không giảng giải thêm.

## Điều báo cáo không thấy được

- Watermark thống kê trong câu chữ và SynthID trong ảnh: chỉ công cụ của hãng làm ra mới đọc được.
- Kết quả của Turnitin hay máy dò AI khác. Không đoán hộ, không hứa.
- Lịch sử trên OneDrive, Google Docs, máy chủ của trường.
- Trích dẫn có thật nhưng không ủng hộ câu dẫn nó.

Không có mục CAO nghĩa là script không thấy, không phải là an toàn.
