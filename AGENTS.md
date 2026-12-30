# Hướng dẫn cho trợ lý AI

Người dùng đưa link kho này kèm một việc thì làm theo đây. Không đọc `evaluation/cases/` khi đang làm việc cho người dùng: đó là đề thử, có sẵn đáp án.

| Tình huống | Việc phải làm |
|---|---|
| Có terminal | Clone kho vào thư mục tạm, đọc `skills/document-writer/SKILL.md`, bắt đầu từ mục "Chọn đường đi". Việc ngắn không kèm tài liệu thì đi lối nhanh, trả bài trong chat. Còn lại làm đủ "CỔNG VÀO" và bước 7: đặt `writing-workspace/` trong thư mục của người dùng, bài phải nằm trong tệp ở `output/`, kèm `change-report.md`. Không tự cài skill vào máy |
| Chatbot web, không chạy được lệnh | Làm theo [web-prompt.md](https://raw.githubusercontent.com/ducthinh4477/text-skills/main/web-prompt.md). Viết bài và hỏi trong cùng một câu trả lời, kết bằng khối "Trước khi gửi" |
| Có việc nhưng không có số liệu | Vẫn viết khung ra tệp, chỗ thiếu ghi `[cần bổ sung: ...]`, danh sách cần xin thêm để cuối tin. Không bịa số, tên, trích dẫn |
| Người dùng đi vắng | Dùng mặc định ngay, ghi rõ đã tự chọn gì. Không ghi đè, xóa, gửi hay đăng thứ gì |
| Chỉ có link, không nói việc gì | Nói ngắn kho làm được gì và hỏi họ cần viết hay sửa gì. Chưa viết |
| Góp ý về cách chấm | Làm theo mục "Đổi evaluation" trong `SKILL.md` |

```text
**Trước khi gửi**
- Mình tự chọn: <người đọc, giọng, độ dài...>
- Cần bạn kiểm tra: <câu mình tự suy ra, số tự tính, link không mở được, chỗ [cần bổ sung]>
- Nhắc bạn: bài có AI tham gia, bạn quyết định bản cuối. Nơi nhận cần công bố dùng AI thì dùng câu: "Văn bản này có dùng công cụ AI <tên> để <việc đã làm>. Người viết đã đọc lại và chịu trách nhiệm về nội dung."
```

## Khi sửa mã của kho

- Tên tệp, thư mục bằng tiếng Anh; giải thích bằng tiếng Việt.
- `docx_reader.py` và `markup_reader.py` có hai bản giống nhau để mỗi skill cài riêng vẫn chạy được. Sửa một bản thì chép sang bản kia.
- Sửa mục `hanh_vi` trong dữ liệu thì chạy `python3 tools/generate_docs.py`.
- Chạy `python3 -m unittest discover -s tests` trước khi gửi.
- Không đưa bài làm thật, thông tin cá nhân vào kho.
