# Mẫu trình bày

Mỗi tệp `.json` là một bộ lề, phông, cỡ chữ. `inspect_docx.py` dùng để so, `format_docx.py` dùng để sửa.

```
office/general.json              tài liệu văn phòng thông thường, mặc định của skill
office/government.json           văn bản hành chính, theo Phụ lục I Nghị định 30/2020/NĐ-CP
university/general.json          bài nộp chưa có quy định riêng, mặc định của skill
university/it/                   khối công nghệ thông tin
university/management/           khối quản lý, kinh tế (chưa có mẫu, đang chờ đóng góp)
```

Gọi theo đường dẫn, bỏ đuôi: `--profile university/it/hcmute-form5`. Cũng nhận đường dẫn tới một tệp `.json` ở nơi khác, tiện cho mẫu nội bộ không muốn đưa lên kho công khai.

## Thêm mẫu

1. Chép tệp gần giống nhất, đặt tên tiếng Anh: `university/<ngành>/<trường>-<mẫu>.json` hoặc `office/<đơn vị>.json`.
2. Sửa số theo văn bản quy định. Ghi tên văn bản, năm vào `nguon`. Không có văn bản thì nói rõ là tự đặt.
3. Bỏ hẳn mục mà quy định không nói tới. Mục không có trong tệp sẽ không bị kiểm và không bị sửa.
4. Chạy `python3 -m unittest discover -s tests`.

| Khóa | Nghĩa |
|---|---|
| `ten`, `nguon` | Tên hiển thị và nguồn quy định |
| `le` | Lề `tren`, `duoi`, `trai`, `phai`, tính bằng cm |
| `phong`, `gian_dong` | Phông chữ, giãn dòng thân bài |
| `de_muc` | Theo cấp Heading của Word: "1" là chương, "2" là mục 1.1, "3" là 1.1.1 |
| `than_bai`, `bang`, `ten_bang`, `ten_hinh`, `tai_lieu_tham_khao` | Quy cách từng loại đoạn |
| `co` | Cỡ chữ (pt) |
| `dam`, `nghieng`, `hoa` | `true` là phải có, `false` là không được có, bỏ trống là không xét |
| `thut` | Thụt đầu dòng của thân bài, tính bằng cm |
| `danh_sach` | Danh sách: `dau` là vị trí dấu, `chu` là vị trí chữ của cấp 1, tính bằng cm |
| `can` | `left`, `center`, `right`, `both` |

`co`, `gian_dong`, `thut` và lề nhận một số hoặc một khoảng `[13, 14]`. Giá trị đã nằm trong khoảng thì giữ nguyên.
