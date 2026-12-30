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
| Quốc hiệu bị xuống hai dòng | Cột phải hẹp hoặc chữ to | Nới cột phải, thu cột trái, hoặc giảm chữ xuống cỡ 12 |
| Chữ thành ô vuông | Máy đổi PDF thiếu phông | Xuất PDF từ Word để xem, tệp gốc có thể vẫn đúng |

LibreOffice ngắt trang gần giống Word, không giống hẳn. Cần số trang chính xác thì xuất PDF từ Word rồi đưa tệp PDF vào `render_pages.py`.

## Danh sách

**Cấm chấm tròn, ô vuông, mũi tên, ngôi sao ở đầu dòng.** Chỉ dùng một trong hai cách:

| Cách | Dùng khi | Viết |
|---|---|---|
| Gạch đầu dòng | Các ý ngang nhau, không cần nhắc lại bằng số | `-` cho cấp 1, `+` cho cấp nhỏ hơn |
| Đánh thứ tự | Các bước, điều khoản, ý sẽ được nhắc lại ở chỗ khác | Chương, Mục, Tiểu mục, Điều, Khoản, Điểm; hoặc 1, 2, 3 rồi a), b), c) |

Thứ tự theo Phụ lục I Nghị định 30/2020/NĐ-CP, áp cho văn bản hành chính: phần, chương dùng số La Mã; mục, tiểu mục, điều, khoản dùng số Ả Rập, sau số của điều và khoản có dấu chấm; điểm dùng chữ cái tiếng Việt có dấu đóng ngoặc: a), b), c), d), đ), e). Word tự đánh thì nhảy từ d) sang e), thiếu đ), nên phải gõ hoặc sửa tay. Nghị định dùng gạch đầu dòng (-) ở phần Kính gửi và Nơi nhận. Dấu `+` cho cấp nhỏ hơn là quy ước của skill.

- Một danh sách chỉ dùng một cách. Không quá hai cấp; cần cấp thứ ba thì tách thành mục.
- Kiểu `List Bullet` của Word và `python-docx` ra chấm tròn. `format_docx.py --scope bullets` đổi thành `-` và `+`, kể cả chấm tròn gõ tay; ô để tích trong biểu mẫu thì giữ. Còn sót là lỗi nặng, `check_style.py` không cho đạt.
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
| Câu dẫn một dòng ngay trên danh sách | Trái, sát lề |
| Đoạn ngay sau bảng | Cách bảng 6 pt, không dính vào viền |

Vì sao câu dẫn sát lề: "Đội thi cam kết:" chỉ có một dòng, thụt 1,27 cm thì nằm sâu hơn cả dấu gạch bên dưới, nhìn như câu dẫn thuộc về danh sách. Câu dẫn dài từ hai dòng trở lên là một đoạn văn, vẫn thụt đầu dòng. Danh sách nằm ngay dưới đề mục thì không cần thêm câu dẫn.

`format_docx.py` tự xếp theo bảng này (`body`, `headings`, `indent`, `cell-align`), tính theo cả cột chứ không theo từng ô. Mẫu của cơ quan, trường quy định khác thì ghi vào tệp trong `profiles/`: `can`, `thut`, `danh_sach`. Bỏ `cau_dan` khỏi `danh_sach` thì câu dẫn thụt như đoạn văn.

### Trong ô bảng: trên, giữa hay dưới

| Căn dọc | Khi nào |
|---|---|
| Giữa, dùng cho hầu hết bảng | Hàng tiêu đề; ô ngắn đứng cạnh ô nhiều dòng, để mắt dò ngang không bị lệch |
| Trên | Một hàng có từ hai ô dài khoảng năm dòng trở lên, hoặc một ô dài trên mười dòng. Người đọc phải bắt đầu các ô từ cùng một dòng. Cả thân bảng cùng để trên, trừ hàng tiêu đề |
| Dưới, rất hiếm | Hàng tiêu đề có ô một dòng, ô ba dòng mà bên dưới là cột số; dòng ghi tên dưới chỗ ký. Script không tự đặt, và không đổi ô người viết đã đặt |

Khoảng trống trong bảng:

- Chữ không chạm viền: chừa trên và dưới khoảng 0,07 cm, hai bên 0,19 cm.
- Trên và dưới bằng nhau. Đoạn trong ô còn giữ "After 8 pt" của thân bài thì chữ bị đẩy lên, căn giữa vẫn trông lệch.
- Giãn dòng đơn trong ô, kể cả khi thân bài giãn 1,5.
- Cột nhiều chữ được rộng hơn, cột mã, số thu vừa đủ một dòng. Ô cao quá sáu dòng trong khi cột bên còn trống nhiều thì chia lại bề rộng cột trước khi giảm cỡ chữ. Phần này làm tay, script không tự đổi.

`--scope cell-align` làm hai ý đầu, `--scope tables` làm giãn dòng. Ngưỡng nằm ở `o_bang` trong `evaluation/rules.json`: `dong_dai`, `rat_dai`, `dem_doc`.

### Bảng ẩn viền để xếp chữ

Dùng bảng một hàng, nhiều cột rồi chọn **No Border** khi có hai khối chữ phải đứng cạnh nhau và mỗi khối tự căn riêng. Đừng canh bằng dấu cách hay tab: đổi phông hoặc sửa một chữ là lệch.

| Nên dùng | Không dùng |
|---|---|
| Tên cơ quan bên trái, quốc hiệu bên phải | Đoạn văn, danh sách bình thường |
| Hai, ba chỗ ký tên cạnh nhau | Số liệu cần so sánh: để viền Table Grid |
| Logo cạnh tên đơn vị; ảnh cạnh thông tin | Hồ sơ nộp qua cổng có máy đọc tự động, như CV: máy có thể đọc sai thứ tự ô |
| Nhãn và nội dung nhiều dòng: "Kính gửi", "Địa chỉ" | Chỉ một khối chữ cần căn giữa: dùng căn giữa của đoạn |

Cách đặt cho quốc hiệu trên khổ A4, lề trái 3 cm và phải 2 cm, chữ cỡ 12: cột trái 6,8 cm, cột phải 9,2 cm, lề trái và phải của ô 0,05 cm, cả hai căn giữa. Dòng quốc hiệu phải nằm trọn một dòng; chữ cỡ 13 thì riêng cột phải cần 9,7 cm, tên đơn vị dài thì ngắt dòng theo ý. Chữ trong bảng này theo cỡ thân bài, không theo cỡ chữ của bảng số liệu.

`check_style.py` nhắc khi bảng quốc hiệu, chữ ký còn hiện viền, hoặc khi hai khối chữ được canh bằng dấu cách. `format_docx.py --scope table-grid` ẩn viền giúp, `--scope table-rows` giữ khối chữ ký cùng trang với đoạn phía trên. Bảng đã ẩn viền thì script để yên, trừ khi ngay trên nó có dòng "Bảng 2.1".

### Vẽ hình

Hình vẽ ra là **bản nháp để người dùng sửa**, ý trong đầu họ có thể khác. Trước khi vẽ sơ đồ, nói lại bằng một, hai dòng chữ: gồm khối nào, nối ra sao, ví dụ `Nhận hồ sơ → Đủ giấy tờ? → Duyệt; thiếu thì trả lại`. Họ vắng mặt thì cứ vẽ, và ghi dòng đó vào tin nhắn giao bài để họ chỉ ra chỗ sai.

Thứ tự ưu tiên: hình người dùng đưa, rồi mẫu vẽ của họ, rồi mẫu có sẵn. Hình của họ giữ nguyên, không vẽ lại cho giống mẫu, và không bị trừ điểm khi thêm `--own-figures`. `change_report.py` tự nhận ra hình nằm trong bản gốc hoặc tài liệu đã gửi. Mẫu có sẵn không hợp thì viết ô mới trong notebook. Các loại hình và cách thêm mẫu riêng: `templates/README.md`.

Hình tự vẽ phải tạo từ notebook, để ai cũng chạy lại được và số trong hình có chỗ đối chiếu:

```bash
cp templates/figures.ipynb <ws>/output/figures.ipynb       # thay số liệu, xóa ô ví dụ không dùng
cd <ws>/output && python3 -m nbconvert --to notebook --execute --inplace figures.ipynb
```

- Chèn nguyên tệp trong `figures/` vào Word. `check_style.py` so mã băm của ảnh với ảnh notebook in ra, chụp lại hoặc nén lại là không khớp.
- Trong hình chỉ có tên trục, đơn vị, tên nhóm, tên khối, con số. **Không tiêu đề, không ghi chú, không mũi tên kèm lời, không nguồn.**
- Chữ màu đen. Khối, mũi tên, cột, đường có màu; thêm gạch chéo, kiểu nét để in đen trắng vẫn phân biệt được.
- Khối trong sơ đồ không đánh số, không ghi "Bước 1", "GĐ 1". Hàm `so_do` có sẵn vẽ được một hàng, nhiều hàng, có nhánh và có vòng quay lại.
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

Đây là luật riêng của skill, không phải dấu hiệu bài do AI viết: trong bộ đã đo, văn người dùng ngoặc còn nhiều hơn văn AI. Mức trừ điểm nằm ở `evaluation/rules.json`.

## Nhắc tới chương, mục khác

Tham chiếu chéo như "(mục 2.10)" là bình thường trong bài dài. Chỉ bỏ khi nó thay cho lời giải thích. "Như Chương 3 cho thấy" thì nên nói luôn Chương 3 cho thấy điều gì.
