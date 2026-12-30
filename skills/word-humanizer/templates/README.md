# Mẫu vẽ hình

`figures.ipynb` có sẵn sáu ví dụ. Chép ra, giữ ô cần dùng, thay số liệu.

| Loại | Dùng khi | Ô trong notebook |
|---|---|---|
| Cột | So sánh vài nhóm, trước và sau | `figure-1` |
| Đường | Thay đổi theo thời gian | `figure-2` |
| Sơ đồ một hàng | Các bước nối tiếp | `figure-3` |
| Sơ đồ nhiều hàng | Có nhánh, có bước quay lại, nhiều tầng | `figure-4` |
| Thanh ngang | Tên nhóm dài, cần xếp hạng | `figure-5` |
| Tiến độ | Việc nào làm trong tuần nào | `figure-6` |

Danh sách này không giới hạn loại hình được dùng. Ảnh chụp, bản vẽ từ Visio, draw.io, Figma hay hình vẽ tay đều đưa vào bài được.

## Sơ đồ nhiều hàng

```python
so_do([["Nhận hồ sơ", "Đủ giấy tờ?", "Duyệt"],
       [None, "Trả lại bổ sung", None]],
      "figure-4",
      noi=[("Nhận hồ sơ", "Đủ giấy tờ?"), ("Đủ giấy tờ?", "Duyệt", "Đủ"), ("Đủ giấy tờ?", "Trả lại bổ sung", "Thiếu")])
```

Mỗi danh sách con là một hàng, `None` là ô trống. Tên kết bằng dấu hỏi thành hình thoi. Tối đa 5 cột, 6 hàng.

## Thêm mẫu của bạn

- **Chỉ dùng cho mình:** đặt notebook, ảnh mẫu cạnh tài liệu rồi nói với trợ lý "vẽ theo mẫu này". Trợ lý theo mẫu của bạn trước.
- **Góp cho mọi người:** thêm một ô vào `figures.ipynb`, gọi `luu(fig, "tên-tiếng-anh")` ở cuối, dùng số giả định, và thêm một dòng vào bảng trên.

Muốn đổi màu cho cả bộ thì sửa `NEN` và `NET` ở ô đầu tiên. Muốn đổi quy định về hình thì dùng `scripts/evaluation.py`.
