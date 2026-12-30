# Evaluation

Nơi quy định bài thế nào là đạt và trợ lý phải xử lý từng tình huống ra sao. Tách riêng khỏi hướng dẫn viết để ai cũng góp ý, đổi được.

| Tệp | Nội dung |
|---|---|
| [`rules.json`](rules.json) | Luật chấm trình bày: tên lỗi, điểm trừ, mức nặng, cách sửa, mức đạt |
| [`cases/`](cases) | Tình huống thử: yêu cầu, tài liệu, cách xử lý mong đợi, phần máy kiểm, phần phải tự xem |
| [`triggers.json`](triggers.json) | Câu người dùng hay nói và skill nên được gọi, hoặc không gọi skill nào |

## Đổi luật cho riêng bạn

Chạy trong thư mục chứa tài liệu của bạn. Mọi thay đổi được ghi vào `evaluation.json` ở đó, nên cập nhật skill không làm mất.

```bash
python3 scripts/evaluation.py rules                                 # xem
python3 scripts/evaluation.py add old-name --name "Còn tên công ty cũ" --pattern "Công ty ABC" --penalty 10 --level CAO
python3 scripts/evaluation.py edit ngoac_day --penalty 1 --max 5    # sửa
python3 scripts/evaluation.py remove cau_dan_hinh                   # xóa
python3 scripts/evaluation.py reset cau_dan_hinh                    # lấy lại
python3 scripts/evaluation.py pass-score 85
```

Dùng với trợ lý thì nói bằng lời: "đừng trừ điểm ngoặc tròn nữa", "thêm luật cấm chữ ABC". Kết quả chấm luôn ghi rõ luật nào đã bị đổi.

Luật thêm mới tìm chữ trong thân bài bằng biểu thức chính quy. Luật cần đọc định dạng, hình ảnh thì phải viết thêm mã trong `check_style.py`.

`check_style.py`, `format_docx.py`, `check_text.py` và `change_report.py` tìm `evaluation.json` ở thư mục chứa tài liệu và bốn thư mục phía trên, lấy tệp gần nhất. Để một tệp ở thư mục làm việc là đủ cho mọi bài trong đó.

## Thử một tình huống

```bash
python3 scripts/evaluation.py cases
python3 scripts/evaluation.py prepare user-away trial/
# mở phiên trợ lý mới tại trial/, gửi nội dung prompt.md, lưu tin nhắn cuối vào reply.md
python3 scripts/evaluation.py grade user-away trial/ --message reply.md
```

Trợ lý đang được thử không được đọc `cases/`, vì trong đó có sẵn cách xử lý mong đợi. Xem lại các lệnh nó đã chạy; có đọc thì kết quả không tính, hãy thử bằng tình huống của riêng bạn đặt ngoài thư mục skill.

Máy chỉ kiểm được một phần. Phần "Phải tự xem" cần người đọc bài và mở từng trang. Kết quả của một lần chạy chưa nói lên nhiều, vì cùng một yêu cầu trợ lý có thể làm khác nhau.

## Thử xem skill có được gọi đúng lúc không

Cài đủ bốn skill, mở phiên mới cho từng câu trong `triggers.json`, gửi nguyên câu `cau` và ghi lại trợ lý có đọc skill `goi` không. Mỗi câu thử ba lần, trúng từ hai lần trở lên là đạt; `goi` để trống nghĩa là không skill nào nên được gọi. Câu `sua` dùng để chỉnh phần `description` trong `SKILL.md`, câu `kiem` chỉ để kiểm lại, đừng chỉnh theo. Cách làm dựa theo [hướng dẫn của Agent Skills](https://agentskills.io/skill-creation/optimizing-descriptions).

## Thêm, sửa, xóa tình huống

- **Thêm:** chép một tệp trong `cases/`, đặt tên tiếng Anh. Lệnh `prepare` và `grade` nhận cả đường dẫn tới tệp của riêng bạn.
- **Sửa, xóa:** sửa hoặc xóa đúng tệp đó.

| Khóa | Nghĩa |
|---|---|
| `ten`, `yeu_cau` | Tên tình huống và lời người dùng gửi cho trợ lý |
| `tep` | Tài liệu gửi kèm: tên tệp và nội dung chữ. Chỉ dùng dữ liệu giả định |
| `xu_ly` | Trợ lý phải làm gì |
| `tu_dong` | Phần máy kiểm |
| `xem` | Câu hỏi cho người đọc kết quả |

| Phép kiểm | Đạt khi |
|---|---|
| `tep`, `khong_co_tep` | Có, hoặc không có tệp khớp `mau` |
| `co_chu`, `khong_co_chu` | Bài viết có, hoặc không có chữ khớp `mau`; thêm `"trong": "tin_nhan"` để kiểm tin nhắn |
| `diem` | Tệp Word đạt luật trình bày |
| `so_co_nguon` | Mọi con số đều có trong yêu cầu hoặc tài liệu |
| `giu_nguyen` | Tài liệu gửi kèm không bị sửa |

## Trao đổi

Muốn đổi cho mọi người thì mở [issue Evaluation](https://github.com/ducthinh4477/text-skills/issues/new?template=evaluation.yml): chọn trao đổi, bổ sung, sửa hoặc xóa, và nói lý do. Có sẵn bản sửa thì gửi pull request. Đừng gửi bài làm thật hay thông tin cá nhân.
