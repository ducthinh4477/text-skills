# Thay đổi

## 1.0.0 (27/12/2026)

Bản công khai đầu tiên, chuẩn hóa từ bốn skill dùng nội bộ.

### word-humanizer

- Tách một tệp quy tắc thành dữ liệu, tài liệu và script.
- Bộ lề và cỡ chữ cũ được ghi là "chuẩn HCMUTE" nhưng không khớp Mẫu 5 của Khoa CNTT. Nay đổi tên thành `tuy-chinh`, và thêm bộ `hcmute-cntt-mau5`.
- Bỏ lệnh cấm tuyệt đối gạch dài, gạch vừa: số đo không ủng hộ việc coi chúng là dấu hiệu AI.
- Bỏ lệnh cấm tham chiếu chéo như "(mục 2.10)" và cấm "vậy nên", "cho nên".

### document-parser

- Đọc được bảng và số thứ tự tự động của Word. Trước đây danh mục đánh số tự động mất số, nên dễ bị gộp thành một mục.
- Lấy danh mục tham khảo cuối cùng khi bài có nhiều danh mục.
- Không còn nhận `.doc`, vì thư viện cũ cũng không đọc được.
- `.docx` không cần thư viện ngoài.

### citation-verifier

- DOI của arXiv, Zenodo không còn bị kết luận là bịa: tra thêm DataCite và doi.org khi CrossRef không có.
- DOI tồn tại chưa đủ để coi là đúng; phải khớp tiêu đề và tác giả hoặc năm.
- Đổi `HALLUCINATED_FAKE` thành `ID_NOT_FOUND`, và thêm `LINK_ALIVE` cho mục chỉ có liên kết.
- Không lấy nhầm năm từ mã arXiv hoặc ngày truy cập. Thử lại khi dịch vụ giới hạn tần suất.

### rubric-evaluator

- Rubric chuyển sang JSON; các mức điểm liền nhau, không còn khoảng trống giữa 1,3 và 1,4.
- Bỏ quy tắc tự trừ 50% tổng điểm khi nghi trích dẫn bịa. Việc kết luận gian lận thuộc về người chấm.
- Xuất CSV thay cho Excel, không cần pandas.
