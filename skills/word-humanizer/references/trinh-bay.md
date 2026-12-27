# Trình bày

Hỏi khoa hoặc giảng viên bản quy định đang áp dụng trước. Các số dưới đây nằm ở mục `trinh_bay` của tệp dữ liệu, sửa ở đó thì `soat_docx.py --quy-cach` dùng theo.

## Hai bộ quy cách

| Mục | `hcmute-cntt-mau5` | `tuy-chinh` |
|---|---|---|
| Nguồn | Mẫu 5, Khoa CNTT, Trường ĐH Sư phạm Kỹ thuật TP.HCM | Quy tắc riêng của tác giả skill |
| Lề trên / dưới / trái / phải (cm) | 2 / 2 / 3 / 2 | 2,5 / 2,5 / 3,5 / 2 |
| Tên chương | 14, in hoa, đậm, giữa | 16, đậm, giữa |
| Mục cấp 1 (1.1) | 13, in hoa, đậm, trái | 14, đậm, trái |
| Mục cấp 2 (1.1.1) | 13, đậm, trái | 13, đậm nghiêng, trái |
| Mục cấp 3 | 13, nghiêng, trái | |
| Thân bài | 13, đều hai bên, giãn dòng 1,5 | như bên trái |
| Chữ trong bảng | 12 | 12 |
| Tên bảng | 11, đậm, giữa, trên bảng | 13, giữa, trên bảng |
| Tên hình | 11, đậm, giữa, dưới hình | 13, nghiêng, giữa, dưới hình |
| Tài liệu tham khảo | 11, trái, xếp theo từ điển | |

Phông chữ cả hai bộ là Times New Roman, khổ A4. Trong tệp dữ liệu, `de_muc` đánh số theo Heading của Word: "1" là tên chương, "2" là mục 1.1.

Hai bộ khác nhau nhiều, nên đừng trộn. Máy không kiểm được mọi thứ: vị trí tên bảng, số trang, thứ tự tài liệu tham khảo phải xem bằng mắt.

## Danh sách

- Dùng `-` cho cấp 1 và `+` cho cấp 2, không dùng chấm tròn.
- Các bước có thứ tự thì đánh số.
- Viết hoa chữ đầu. Dấu câu cuối dòng thống nhất trong cả bài: hoặc có hết, hoặc không có.
- Danh sách dài liên tục khó đọc. Các ý có quan hệ với nhau thì viết thành đoạn.

## Hình và bảng

- Mỗi hình, bảng được nhắc trong phần chữ, và đứng gần chỗ nhắc.
- Đánh số theo chương: Hình 2.1, Bảng 2.1.
- Khối trong sơ đồ ghi tên ngắn, giải thích để ở phần chữ.
- Bảng không tô nền, có viền mảnh, hàng đầu in đậm và lặp lại khi sang trang.
- Cột số căn phải hoặc căn theo dấu thập phân thì dễ so hơn. Khoa yêu cầu căn giữa thì theo khoa.
- Số trong phần chữ, bảng và hình phải khớp nhau, cùng cách viết dấu thập phân.

## Nhắc tới chương, mục khác

Tham chiếu chéo như "(mục 2.10)" là bình thường trong bài dài. Chỉ bỏ khi nó thay cho lời giải thích. "Như Chương 3 cho thấy" thì nên nói luôn Chương 3 cho thấy điều gì.
