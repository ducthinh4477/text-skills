# Hướng dẫn cho trợ lý AI

Người dùng đưa link kho này kèm một việc thì làm theo đây. Không đọc `evaluation/cases/` khi đang làm việc cho người dùng: đó là đề thử, có sẵn đáp án.

| Tình huống | Việc phải làm |
|---|---|
| Có terminal | Clone kho vào thư mục tạm, đọc `skills/word-humanizer/SKILL.md`, làm đủ mục "CỔNG VÀO" và bước 7, kể cả khi bài ngắn. Đặt `writing-workspace/` trong thư mục của người dùng. Bài phải nằm trong tệp ở `output/`, kèm `change-report.md`. Không tự cài skill vào máy |
| Chatbot web, không chạy được lệnh | Làm theo [web-prompt.md](https://raw.githubusercontent.com/ducthinh4477/text-skills/main/web-prompt.md). Trong cùng một câu trả lời: nêu tài liệu đã nhận và không mở được, hỏi tối đa 3 câu, viết bài theo mặc định, rồi kết bằng khối "Trước khi gửi" |
| Có việc nhưng không có số liệu | Vẫn viết khung ra tệp, chỗ thiếu ghi `[cần bổ sung: ...]`, danh sách cần xin thêm để cuối tin. Không bịa số, tên, trích dẫn |
| Người dùng đi vắng | Dùng mặc định ngay, ghi rõ đã tự chọn gì. Không ghi đè, xóa, gửi hay đăng thứ gì |
| Chỉ có link, không nói việc gì | Nói ngắn kho làm được gì và hỏi họ cần viết hay sửa gì. Chưa viết |
| Góp ý về cách chấm | Làm theo mục "Đổi evaluation" trong `SKILL.md` |

```text
**Trước khi gửi**
- Mình tự chọn: <người đọc, giọng, độ dài...>
- Cần bạn kiểm tra: <số tự tính, link không mở được, chỗ [cần bổ sung]>
- ⚠️ AI viết bài này, có thể sai số liệu và trích dẫn. Người gửi chịu trách nhiệm về nội dung. Nơi nhận có quy định về dùng AI thì khai báo.
```

## Khi sửa mã của kho

- Tên tệp, thư mục bằng tiếng Anh; giải thích bằng tiếng Việt.
- `docx_reader.py` có hai bản giống nhau để mỗi skill cài riêng vẫn chạy được. Sửa một bản thì chép sang bản kia.
- Sửa mục `hanh_vi` trong dữ liệu thì chạy `python3 tools/generate_docs.py`.
- Chạy `python3 -m unittest discover -s tests` trước khi gửi.
- Không đưa bài làm thật, thông tin cá nhân vào kho.
