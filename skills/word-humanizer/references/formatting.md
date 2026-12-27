# Trình bày

Hỏi cơ quan, khoa hoặc giảng viên bản quy định đang áp dụng trước. Không có thì giữ định dạng của tệp, hoặc chọn một mẫu trong [profiles/](../profiles/README.md). Đừng trộn hai mẫu.

## Sửa đúng phạm vi

Người dùng nói "không đụng lề", "cỡ chữ chương giữ nguyên" thì chỉ mở đúng phần được sửa:

```bash
python3 scripts/format_docx.py essay.docx -o out.docx --profile university/general --scope headings-2,captions,table-rows
```

`--dry-run` liệt kê trước khi ghi. Chuẩn hóa vừa đủ: tệp đã dùng được mà lệch nửa cỡ chữ ở một bảng thì không cần sửa cho bằng hết.

## Xem bằng mắt

Đúng số trong XML chưa chắc nhìn ổn. Trước khi giao, đổi ra ảnh và mở từng ảnh:

```bash
python3 scripts/render_pages.py out.docx -o pages/
```

1. Mở `contact-sheet-*.png` để tìm trang trống, hình to nhỏ lệch nhau, đề mục rơi cuối trang.
2. Mở `page-NNN.png` của trang script nhắc tới và trang có bảng, bìa, mục lục.
3. Sửa trong `.docx`, chụp lại, xem lại đúng trang đó. Lặp tới khi không còn chỗ vướng, thường hai, ba vòng.

| Nhìn thấy | Thường do | Cách sửa |
|---|---|---|
| Bảng bị cắt sang trang sau | Thiếu "giữ cùng trang" | `--scope table-rows`; bảng vẫn dài quá thì giảm cỡ chữ bảng 0,5 đến 1 pt, không xuống dưới 10 |
| Nửa trang trống | Hình hoặc bảng lớn bị đẩy sang trang sau | Thu hình, hoặc đưa đoạn chữ phía sau lên trước hình |
| Đề mục nằm cuối trang | Kiểu đề mục mất "Keep with next" | Bật lại trong kiểu Heading |
| Số trang mục lục sai | Mục lục chưa cập nhật | Trong Word: Ctrl+A rồi F9 |
| Chữ thành ô vuông | Máy đổi PDF thiếu phông | Xuất PDF từ Word để xem, tệp gốc có thể vẫn đúng |

LibreOffice ngắt trang gần giống Word, không giống hẳn. Cần số trang chính xác thì xuất PDF từ Word rồi đưa tệp PDF vào `render_pages.py`.

## Danh sách

- Dùng `-` cho cấp 1 và `+` cho cấp 2, không dùng chấm tròn.
- Các bước có thứ tự thì đánh số.
- Viết hoa chữ đầu. Dấu câu cuối dòng thống nhất trong cả bài: hoặc có hết, hoặc không có.
- Danh sách dài liên tục khó đọc. Các ý có quan hệ với nhau thì viết thành đoạn.

## Hình và bảng

- Mỗi bảng được nhắc trong phần chữ và đứng gần chỗ nhắc. Hình thì đặt ngay sau câu dẫn, xem mẫu ở mục "Vẽ hình".
- Đánh số theo chương: Hình 2.1, Bảng 2.1.
- Bảng dùng kiểu `Table Grid` có sẵn của Word: viền đen mảnh, không tô nền, hàng đầu in đậm và lặp lại khi sang trang.
- Dưới mỗi hình là tên hình, rồi một đoạn văn nói người đọc nên nhìn gì và số đó nghĩa là gì.
- Số trong phần chữ, bảng và hình phải khớp nhau, cùng cách viết dấu thập phân.

### Cái nào căn giữa, cái nào căn trái

| Thành phần | Căn |
|---|---|
| Đoạn văn, ý trong danh sách | Đều hai bên; đoạn văn thụt đầu dòng 1,27 cm |
| Đề mục mọi cấp | Trái, không thụt |
| Hình, tên hình, tên bảng | Giữa, không thụt |
| Hàng đầu của bảng | Giữa |
| Cột số ngắn, mã, mức độ, trạng thái: tối đa 16 ký tự | Giữa |
| Cột số dài hơn 7 ký tự như tiền | Phải, để các hàng đơn vị thẳng nhau |
| Cột chữ dài, và cột đầu ghi tên hàng | Trái |
| Danh sách | Dấu ở 0,63 cm, chữ ở 1,27 cm |
| Đoạn ngay sau bảng | Cách bảng 6 pt, không dính vào viền |

`format_docx.py` tự xếp theo bảng này (`body`, `headings`, `indent`, `cell-align`), tính theo cả cột chứ không theo từng ô. Mẫu của cơ quan, trường quy định khác thì ghi vào tệp trong `profiles/`: `can`, `thut`, `danh_sach`.

### Vẽ hình

Hình tự vẽ phải tạo từ notebook, để ai cũng chạy lại được và số trong hình có chỗ đối chiếu:

```bash
cp templates/figures.ipynb <ws>/output/figures.ipynb       # thay số liệu, xóa ô ví dụ không dùng
cd <ws>/output && python3 -m nbconvert --to notebook --execute --inplace figures.ipynb
```

- Chèn nguyên tệp trong `figures/` vào Word. `check_style.py` so mã băm của ảnh với ảnh notebook in ra, chụp lại hoặc nén lại là không khớp.
- Trong hình chỉ có tên trục, đơn vị, tên nhóm, tên khối, con số. **Không tiêu đề, không ghi chú, không mũi tên kèm lời, không nguồn.**
- Chữ màu đen. Khối, mũi tên, cột, đường có màu; thêm gạch chéo, kiểu nét để in đen trắng vẫn phân biệt được.
- Khối trong sơ đồ không đánh số, không ghi "Bước 1", "GĐ 1". Dùng hàm `so_do([...], "figure-3")` có sẵn.
- Câu ngay trước hình kết bằng dấu hai chấm, không viết "như minh họa trên Hình 7.1":

```text
Phòng ban không nên triển khai đại trà ngay mà nên chia thành ba giai đoạn kiểm chứng:
[hình: Chuẩn bị mẫu → Thử nghiệm nhỏ → Đánh giá mở rộng]
Hình 7.1. Lộ trình thử nghiệm bộ công cụ trong phòng ban
Ở giai đoạn chuẩn bị mẫu, bộ phận kỹ thuật...
```

- Giao kèm `figures.ipynb` cùng tệp Word.
- Máy không chạy được notebook thì không vẽ hình. Dùng bảng, và nói rõ lý do.
- Ảnh chụp màn hình, ảnh người dùng đưa thì không cần notebook và giữ nguyên màu. Tự xem trong ảnh có chữ màu hay lời giải thích không.

## Màu, chữ nghiêng, ngoặc tròn

- Luật màu chỉ áp cho chữ và đường kẻ trong Word. Mọi chữ màu đen, kể cả đề mục, liên kết, đầu trang, chân trang. Kiểu Heading và Caption mặc định của `python-docx` là **màu xanh**, phải chạy `format_docx.py` mới về đen.
- Cần nhấn mạnh thì in đậm, và dùng ít. Chữ nghiêng nhỏ khó đọc khi in, nên lưu ý và nguồn viết chữ đứng.
- Ngoặc tròn làm câu đứt quãng. Ý quan trọng thì đưa vào câu, ý phụ thì bỏ. Giữ ngoặc cho trích dẫn, tên viết tắt ở lần đầu.

| Dồn ngoặc | Viết lại |
|---|---|
| Doanh thu (quý ba) tăng (12%) nhờ cửa hàng mới (bốn điểm) | Doanh thu quý ba tăng 12% nhờ bốn cửa hàng mới |

Đây là luật riêng của skill, không phải dấu hiệu bài do AI viết: trong bộ đã đo, văn người dùng ngoặc còn nhiều hơn văn AI. Mức trừ điểm nằm ở `quy_uoc.trinh_bay` trong `data/behavior-and-structure.json`.

## Nhắc tới chương, mục khác

Tham chiếu chéo như "(mục 2.10)" là bình thường trong bài dài. Chỉ bỏ khi nó thay cho lời giải thích. "Như Chương 3 cho thấy" thì nên nói luôn Chương 3 cho thấy điều gì.
