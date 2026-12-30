# Thay đổi

## 2.12.1 (30/12/2026)

Sửa sau khi giao việc thử cho Codex và Antigravity bằng dữ liệu tự đặt.

- Lối nhanh: không chèn chỗ trống cho điều phụ như mã đơn, khung giờ; không thêm nguyên nhân, đền bù, lời hứa; câu công bố dùng AI được điền sẵn.
- `check_text.py`, `change_report.py`: báo khi một ý như "6 phòng" bị bỏ mà số 6 vẫn còn ở chỗ khác. Trước đây ghi là "Số bị mất: không".
- Báo cáo thay đổi không còn báo nhầm tệp tạm trong thư mục ẩn là tệp của bạn bị xóa.
- Số lượng trong câu lệch với danh sách kể tên thì trợ lý giữ nguyên và báo lại, không tự bỏ.
- README: cách gọi thẳng tên skill khi trợ lý không tự chọn.

## 2.12.0 (30/12/2026)

- **Đổi tên:** `word-humanizer` thành `document-writer`, vì skill viết và sửa mọi loại văn bản chứ không riêng tệp Word, và không dùng để che việc có AI. Đã cài bản cũ thì xóa thư mục `word-humanizer` rồi cài lại; `evaluation.json` của bạn vẫn dùng được. Tên script, tùy chọn và luật chấm giữ nguyên.
- **Đổi hành vi:** thêm lối nhanh. Việc ngắn, không kèm tài liệu thì trợ lý viết ngay trong chat, không tạo thư mục, không chờ, vẫn kèm lời nhắc. Có tệp hoặc bài dài thì quy trình như cũ.
- `SKILL.md` của `document-writer` gọn hơn, chi tiết trình bày để ở `references/formatting.md`. Bốn skill khai báo `compatibility`.
- `check_text.py`: báo khi chữ chép từ PDF bị ngắt dòng nên số đo không đáng tin; nhắc đoạn dài trên 150 chữ.
- `evaluation/triggers.json`: câu thử xem skill có được gọi đúng lúc không.

## 2.11.0 (30/12/2026)

- Markdown và LaTeX: `check_text.py`, `list_traces.py`, `change_report.py` đọc `.tex`; với cả `.md` và `.tex` thì bỏ qua khối mã, khai báo đầu tệp, công thức, và báo phần nào trong đó khác bản gốc. Trước đây `.md` bị báo nhầm `**in đậm**` là lỗi gõ, khối `~~~` bị tính là lời văn.
- `document-parser` nhận thêm `.tex`, `.md`. `citation-verifier` đọc thẳng `.bib`.
- Mẫu `office/government`: thêm cỡ và nét chữ đề mục, kèm bảng thể thức theo Phụ lục I Nghị định 30/2020/NĐ-CP để đối chiếu tay.
- Sửa lỗi `format_docx.py` đổi dòng địa danh, ngày tháng in nghiêng thành chữ đứng, trái Nghị định 30.
- Sửa lỗi bỏ qua kiểu chữ gắn riêng cho run, làm dòng mã phông Consolas bị đổi thành Times New Roman.
- README: ảnh trước và sau, báo cáo thay đổi mẫu.

## 2.10.0 (30/12/2026)

- **Đổi hành vi:** cấm chấm tròn, ô vuông, mũi tên ở đầu dòng. `check_style.py` coi là lỗi CAO, trước đây bỏ sót nên tệp còn chấm tròn vẫn được 100. Chỉ dùng `-`, `+` hoặc đánh thứ tự.
- `format_docx.py --scope bullets`, mặc định bật: đổi cả danh sách tự động lẫn chấm tròn gõ tay. `List Bullet 2` được hiểu là cấp hai. Ô để tích trong biểu mẫu giữ nguyên.
- Hướng dẫn đánh thứ tự Chương, Mục, Điều, Khoản, Điểm theo Phụ lục I Nghị định 30/2020/NĐ-CP.
- `web-prompt.md`: danh sách trong bài đánh số, vì khung chat hiện dấu gạch thành chấm tròn.

## 2.9.0 (30/12/2026)

- `scan_input.py`: soát tài liệu nhận vào trước khi đọc, gồm macro, tệp giả dạng, liên kết tải ngoài, chữ ẩn, câu ra lệnh cho AI. `workspace.py add` tự gọi; trợ lý chỉ đọc chữ, báo một lần rồi làm tiếp.
- Căn dọc trong ô bảng: mặc định giữa, để trên khi hai cột chữ dài đọc song song, giữ nguyên ô đã đặt dưới. Chừa khoảng trống đều giữa chữ và viền, giãn dòng đơn trong ô. Trước đây bảng căn ngang đúng thì bị bỏ qua phần căn dọc.
- Bảng ẩn viền để xếp quốc hiệu, chữ ký, nhãn và nội dung: nhận ra và để yên; còn hiện viền thì nhắc và tự ẩn. Nhắc khi canh chữ bằng dấu cách, tab. Khối chữ ký không rơi một mình sang trang mới.
- **Đổi hành vi:** câu dẫn một dòng ngay trên danh sách sát lề, không thụt 1,27 cm. Bỏ `cau_dan` trong mẫu thì về cách cũ.
- `so_do` vẽ được nhiều hàng, có nhánh, vòng quay lại. Thêm mẫu thanh ngang, tiến độ. Hình của người dùng không bị chấm cách vẽ. `templates/README.md` chỉ cách thêm mẫu riêng.
- Sửa lỗi đoạn ngắn không được đổi giãn dòng nên thưa hơn đoạn dài.
- Bốn luật chấm mới, ba tình huống thử mới.

## 2.8.0 (30/12/2026)

- Giao bài theo thứ tự văn bản, việc nên làm, dấu vết trong tệp, câu công bố dùng AI viết sẵn. Lời nhắc nói một lần, kèm cách làm, không bắt xác nhận.
- `list_traces.py`: liệt kê nhãn AI, watermark, thông tin nguồn gốc ảnh, ký tự ẩn, mã sót lại từ chatbot; so với bản gốc xem có mất gì không. Tìm được cả nhãn trong `customXml` và thuộc tính tệp, trước đây bỏ sót.
- **Đổi hành vi:** `clean_docx.py` không tự xóa ký tự ẩn nữa. Muốn xóa thì thêm `--hidden-chars`. Báo cáo ghi rõ ký tự nào đã bỏ.
- `DISCLAIMER.md` viết lại thành Tuyên bố miễn trừ trách nhiệm, có phần về dấu vết AI và các quy định của Việt Nam. README đổi tiêu đề cho rõ, thêm mục "Bạn nhận được gì".
- `audiences/`: chỗ để thêm cách ứng xử với từng bên nhận văn bản, chưa có mẫu.

## 2.7.0 (27/12/2026)

- README: thêm ví dụ trước và sau, lệnh cài `npx skills add` cho nhiều trợ lý; bảng script chuyển sang `scripts/README.md`.
- `web-prompt.md` dùng được cả khi gửi link lẫn khi dán. Quy tắc viết chung cho mọi loại văn bản: không tự thêm ảnh hưởng, mục đích; mỗi ý nói một lần; không kể lại quy tắc.

## 2.6.5 (27/12/2026)

- README: sửa câu nói chatbot miễn phí thường không mở được link GitHub. ChatGPT không đăng nhập mở được; Gemini không đăng nhập thì không.

## 2.6.4 (27/12/2026)

- Đọc được phông theo chủ đề của Word. Trước đây đề mục trong tệp python-docx ra Calibri mà script không thấy, nên không đổi và vẫn chấm 100.
- Luật mới `phong_lan`: trừ 3 điểm mỗi đoạn có phông khác phần còn lại của bài, tối đa 9.

## 2.6.3 (27/12/2026)

- Không mở rộng nguyên nhân ra ngoài điều nguồn ghi; tin nhắn trả kết quả phải kể các câu tự suy ra. Phiên thử đạt 100/100 vẫn gán cả 5 lần dừng máy cho một lỗi mà sổ chỉ nhắc chung.
- Báo cáo thay đổi: nói rõ mục "Tạo mới" không tính `writing-workspace/`; tách câu hỏi khỏi phần trợ lý tự chọn.

## 2.6.2 (27/12/2026)

- `web-prompt.md`: không tự thêm việc đã bàn, đã chốt, hậu quả; khối cuối bài phải kể câu tự suy ra và tên từng chỗ `[cần bổ sung]`; không hỏi cho đủ 3 câu.
- Đề thử `web-chatbot` đổi sang cách dán `web-prompt.md`.

## 2.6.1 (27/12/2026)

Sửa sau khi thử trên Gemini web không đăng nhập và ba phiên Antigravity cách ly.

- Thêm `web-prompt.md`: bản rút gọn để dán vào chatbot web, vì Gemini khách không mở được link GitHub, kể cả link raw.
- Trợ lý không đọc `evaluation/cases/` khi đang làm việc: phiên thử đã đọc trúng đáp án của chính nó.
- README chia phần cài đặt theo nơi dùng: trợ lý có terminal, chatbot web.

## 2.6.0 (27/12/2026)

- Evaluation tách riêng vào `evaluation/`: `rules.json` là luật chấm, chuyển từ `quy_uoc.trinh_bay`; `cases/` có 8 tình huống thử.
- `evaluation.py`: người dùng thêm, sửa, xóa luật cho riêng mình, ghi vào `evaluation.json`; chuẩn bị và chấm một tình huống. Điểm và báo cáo ghi rõ luật nào đã đổi.
- Mẫu issue Evaluation để trao đổi, bổ sung, sửa, xóa.
- README viết lại gọn. Phần dành cho trợ lý AI chuyển sang `AGENTS.md`.
- Tệp do trợ lý tạo đặt tên tiếng Anh.

## 2.5.1 (27/12/2026)

Phiên thử bản 2.4.0 được máy chấm 100 điểm, nhưng xem từng trang thì dấu đầu dòng vẫn sát lề và chữ dính vào viền bảng. Chấm lại bằng bản này, tệp đó được 79.

- Sửa cách đọc lề danh sách: kiểu `List Bullet` không còn bị tính nhầm mức thụt đầu dòng của `Normal`.
- Sửa cách đọc giãn dòng khi đoạn chỉ đặt khoảng cách trên, dưới.
- Đoạn ngay sau bảng phải cách bảng. `check_style.py` báo, `format_docx.py --scope indent` tự sửa.

## 2.5.0 (27/12/2026)

Rút từ một lần sửa bảng phân công theo thói quen của người chấm. Ví dụ trong kho đều là giả định.

- `grill-user.md`: dự đoán trước, sửa sau; tách điều đã biết với lời đoán; thêm kiểu người chấm nghiêm khắc, dò từng mục với tệp Word.
- `office-genres.md`: bảng phân công nhiệm vụ, bảy quy tắc và bốn ví dụ trước, sau, lý do.
- `voice.md`: so bản gốc, bản trợ lý và bản người dùng chốt để học giọng, nhưng vẫn soát bản đã chốt.
- `change_report.py`: báo tên riêng, con số có trong cột nhiệm vụ mà thân bài không có.
- `check_style.py`: báo chữ khác cỡ trong cùng một cột của bảng.

## 2.4.0 (27/12/2026)

Sửa theo góp ý trên bản 21 trang của phiên thử 2.3.0. Luật màu ở bản 2.3 bị hiểu sai: chỉ **chữ** phải đen trắng, còn khối, mũi tên, cột trong hình phải có màu.

- Notebook mẫu: chữ đen, khối và mũi tên có màu, từ chối khối đánh số. Thêm hàm `so_do`, chữ chỉ xuống dòng khi rộng hơn khối.
- `format_docx.py` thêm `indent` (thụt đầu dòng, lùi danh sách, căn giữa hình) và `cell-align` (căn ô bảng theo loại dữ liệu của cột).
- Mẫu `office/general` và `university/general`: căn đều hai bên, thụt đầu dòng 1,27 cm, đề mục căn trái. `office/government` thêm thụt 1 đến 1,27 cm.
- `check_style.py` thêm các luật trên và `--profile`, để mẫu của trường có chương căn giữa không bị trừ. Bỏ luật cấm màu trong hình.
- `table-rows` giữ câu dẫn kết bằng dấu hai chấm cùng trang với danh sách hoặc hình ngay sau nó.
- Câu ngay trước hình kết bằng dấu hai chấm, thay cho "như minh họa trên Hình 7.1".

## 2.3.1 (27/12/2026)

Sửa theo phiên thử bản 2.3.0: đề cũ, cùng mô hình, điểm trình bày từ 0 lên 100, nhưng xem bằng mắt vẫn thấy ba chỗ script bỏ qua.

- Báo khi câu nói số nhóm khác số hàng của bảng được nhắc tới.
- Notebook mẫu đổi số trên trục và nhãn cột sang dấu phẩy thập phân, cho khớp phần chữ.
- Bảng có viền trên bìa cũng phải là Table Grid; khung không viền vẫn được giữ.

## 2.3.0 (27/12/2026)

Luật trình bày có trừ điểm, theo góp ý khi đọc bản 19 trang của phiên thử trước. Chấm lại bằng bản này, tệp đó được 0/100.

- `check_style.py`: chấm từ 100. Trừ nặng nhất là màu xanh dương, kể cả trong hình; rồi tới lời giải thích nằm trong hình, bảng khác Table Grid, chữ nghiêng nhỏ, dồn ngoặc tròn. Mức trừ sửa được trong `quy_uoc.trinh_bay`.
- `templates/figures.ipynb`: notebook vẽ hình đen trắng, tự từ chối hình có tiêu đề, chữ dài hoặc có màu. Ảnh trong Word được so với ảnh notebook in ra.
- `format_docx.py` thêm ba phần `black-white`, `table-grid`, `italics`. Chạy mặc định thì có cả ba; muốn giữ màu của mẫu thì chọn bằng `--scope`.
- `change_report.py` ghi điểm trình bày và từng lỗi. `check_text.py` nhắc khi dồn ngoặc tròn.

## 2.2.3 (27/12/2026)

- Báo khi độ rộng ô không khớp lưới cột, lỗi làm PDF vẽ các cột rộng bằng nhau.
- `long-documents.md`: cách đặt độ rộng cột và cỡ chữ cho số trang.

## 2.2.2 (27/12/2026)

- Báo mục CAO khi mã tài liệu nội bộ (S01, S02) còn trong bài giao đi. Phiên thử trước để lọt 105 chỗ.
- `long-documents.md`: giới hạn số liệu trong phần chính, các lỗi trình bày hay sót khi xem trang.
- Số trang trong mục lục không còn bị coi là số lạ.

## 2.2.1 (27/12/2026)

Sửa theo kết quả một phiên Antigravity cách ly viết báo cáo 19 trang bằng bản 2.2.0.

- Nhắc khi bảng chứa hơn 40% số chữ, và khi tên tệp, lệnh, mã dày đặc trong bài cho người không làm kỹ thuật.
- `long-documents.md`: viết cho người nhận, khi nào dùng bảng, cách điền sẵn mục lục.
- Tệp Word do trợ lý tự tạo thì luôn chạy `format_docx.py`, để bảng ngắn không bị cắt sang trang.
- Báo khi mục lục trong tệp Word còn trống.
- Hết báo nhầm: chữ "watermark" trong câu văn, số lấy từ tệp mã nguồn, dấu thập phân phẩy và chấm, địa chỉ IP.

## 2.2.0 (27/12/2026)

- `references/long-documents.md`: chia trang, viết từng phần, tạo tệp Word từ đầu.
- README: mẫu dán link bắt đầu bằng lệnh `git clone`, vì "dùng cái này" có lúc bị trợ lý trả lời luôn mà không mở kho.
- Không có số liệu thì vẫn phải giao khung, không chỉ hỏi xin rồi dừng.
- Antigravity `agy -p`: lệnh chạy nền được chờ tới khi xong, theo tài liệu của hãng.

## 2.1.1 (27/12/2026)

- README có mục "Dán link này cho trợ lý AI", cho người chỉ gửi link kho kèm việc cần làm mà không cài skill. Trước đó, chạy thử cho thấy agent bỏ qua không gian riêng và báo cáo, còn chatbot web thiếu câu hỏi và cảnh báo.
- `SKILL.md`: bài ngắn cũng phải qua cổng vào và có báo cáo.

## 2.1.0 (27/12/2026)

- Cổng vào cho tài liệu tham khảo: `workspace.py` cất tệp và link vào không gian riêng, hỏi ngay ở tin nhắn đầu, chờ có hạn, và chỉ cho viết khi đủ dữ liệu hoặc đã ghi mặc định (`references/source-intake.md`).
- Hướng dẫn riêng cho Claude Code, OpenCode, Antigravity, phiên chạy tự động và chatbot web.
- `change_report.py`: báo cáo tệp bị đổi, đoạn bị đổi, số không rõ nguồn, chép nguyên văn, trích dẫn chưa kiểm, mã AI còn sót, chú thích, hình chìm, thông tin nguồn gốc ảnh. Bắt buộc giao kèm mỗi lần tạo hoặc sửa tệp.
- Chatbot web: mỗi câu trả lời kết bằng khối "Trước khi gửi", gồm mặc định đã dùng, chỗ cần kiểm tra và câu nhắc trách nhiệm.
- `DISCLAIMER.md`: cảnh báo rủi ro và giới hạn trách nhiệm.

## 2.0.0 (27/12/2026)

Mở rộng từ tiểu luận sang văn bản văn phòng nói chung.

### Mới

- Trợ lý hỏi về người đọc trước khi viết (`references/grill-user.md`). Người dùng từ chối thì viết theo mặc định.
- `format_docx.py`: chuẩn hóa lề, phông, đề mục, tên hình, tên bảng, bảng theo mẫu. Chọn đúng phần được sửa bằng `--scope`, xem trước bằng `--dry-run`.
- `render_pages.py`: đổi Word, PowerPoint, Excel ra PDF rồi ra ảnh từng trang, kèm ảnh ghép và danh sách trang nên xem kỹ.
- `profiles/`: mẫu trình bày tách khỏi tệp dữ liệu, chia `office/` và `university/<ngành>/`. Có mẫu văn bản hành chính theo Nghị định 30/2020/NĐ-CP. Lề, cỡ chữ, giãn dòng nhận cả khoảng giá trị.
- `references/office-genres.md`: bố cục từng loại văn bản, cách sửa đề mục.

### Thay đổi không tương thích

- Tên tệp, thư mục và tùy chọn dòng lệnh chuyển sang tiếng Anh, ví dụ `soat_docx.py --quy-cach` thành `inspect_docx.py --profile`, `don_docx.py --gach-dau-dong` thành `clean_docx.py --dash-bullets`, `soat_van_ban.py --goc` thành `check_text.py --original`.
- `hcmute-cntt-mau5` thành `university/it/hcmute-form5`. `tuy-chinh` được thay bằng `university/general`: mục 1.1 cỡ 13, tên hình và tên bảng không đậm, không nghiêng.
- Tệp điểm đổi từ `_Diem.json` sang `_scores.json`, bảng gộp từ `bang-diem.csv` sang `scores.csv`.

Cài lại thì xóa bốn thư mục skill cũ trong `~/.claude/skills/` trước khi chép, để không còn script tên cũ.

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
