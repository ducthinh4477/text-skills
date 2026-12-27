# Hướng dẫn chấm

## Chọn mức điểm

Mỗi tiêu chí trong `rubric.json` có các mức dạng `[từ điểm, mô tả]`. Chọn mô tả khớp nhất, rồi cho điểm từ mốc đó tới dưới mốc kế trên. Ví dụ C1 có mốc 1,0 và 1,4: bài "đặt vấn đề rõ nhưng phạm vi rộng" được từ 1,0 tới dưới 1,4.

Không chắc giữa hai mức thì chọn mức thấp và ghi điều còn thiếu để lên mức cao.

## Điều cần tìm

| Tiêu chí | Câu hỏi |
|---|---|
| Mục tiêu | Mục tiêu có đo được không? Phần kết luận có trả lời đúng mục tiêu không? |
| Tổng quan | Có so sánh các công trình hay chỉ liệt kê? Đề tài khác họ ở đâu? |
| Phương pháp | Người khác có làm lại được không? Vì sao chọn cách này mà không chọn cách kia? |
| Thực nghiệm | Có mốc so sánh không? Dữ liệu kiểm tra có lẫn vào huấn luyện không? Số trong chữ có khớp bảng, hình không? |
| Hình thức | Trích dẫn có thật không? Hình, bảng có được nhắc trong bài không? |

## Tệp điểm

```json
{
  "ten_bai": "Tên đề tài",
  "tieu_chi": {
    "C1": {
      "diem": 1.2,
      "bang_chung": [{"trich": "câu nguyên văn", "vi_tri": "Trang 5, Mục 1.1"}],
      "ly_do": "Vì sao ở mức này"
    }
  },
  "tong": 7.4,
  "nhan_xet": "Một hai câu"
}
```

Cần đủ mọi tiêu chí trong rubric. Tránh đưa mã số sinh viên hay thông tin cá nhân vào tệp nếu sẽ chia sẻ.

## Bản phản biện

1. Tóm tắt đề tài trong 3 đến 5 câu, theo đúng điều bài viết.
2. Điểm mạnh, có trích dẫn.
3. Điểm yếu, có trích dẫn và cách sửa.
4. Từ 5 đến 10 câu hỏi bảo vệ, mỗi câu dẫn tới một bảng, hình hoặc mục cụ thể.
5. Những gì chưa kiểm tra được.
