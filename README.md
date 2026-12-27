# text-skills

[![tests](https://github.com/ducthinh4477/text-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ducthinh4477/text-skills/actions/workflows/tests.yml)

Bốn skill cho Claude Code và các trợ lý đọc được định dạng `SKILL.md`, dùng cho văn bản văn phòng tiếng Việt: báo cáo, email, tờ trình, biên bản, kế hoạch, tiểu luận. Trợ lý hỏi bạn về người đọc trước khi viết, sửa theo giọng của bạn, chỉnh định dạng Word và xem lại từng trang bằng ảnh trước khi giao.

| Skill | Làm gì |
|---|---|
| [word-humanizer](skills/word-humanizer/SKILL.md) | Hỏi về người đọc, sửa văn phong, giữ nguyên số liệu; dọn và chuẩn hóa `.docx`; đổi ra ảnh để xem từng trang |
| [document-parser](skills/document-parser/SKILL.md) | Chuyển `.docx`, `.pdf` thành Markdown có mốc trang; tách tài liệu tham khảo |
| [citation-verifier](skills/citation-verifier/SKILL.md) | Đối chiếu tài liệu tham khảo với CrossRef, DataCite, doi.org, arXiv |
| [rubric-evaluator](skills/rubric-evaluator/SKILL.md) | Chấm thử theo rubric, mỗi điểm phải có trích dẫn; gộp thành bảng CSV |

> **Đọc [cảnh báo và giới hạn trách nhiệm](DISCLAIMER.md) trước khi dùng.** AI có thể viết sai số liệu, trích dẫn, hoặc để lại dấu vết trong tệp. Sao lưu tệp gốc, và tự kiểm tra trước khi gửi.

## Dán link này cho trợ lý AI

Không cần cài. Chép mẫu này, thay dòng "Việc":

```text
Bước đầu tiên: chạy git clone https://github.com/ducthinh4477/text-skills vào thư mục tạm,
đọc skills/word-humanizer/SKILL.md rồi làm đủ quy trình trong đó, kể cả báo cáo rủi ro.
Việc: viết báo cáo tháng 11 gửi trưởng phòng, số liệu trong thư mục tham-khao.
Thiếu thông tin thì viết theo mặc định, chỗ thiếu để [cần bổ sung]. Đừng dừng lại hỏi.
```

Chatbot web không chạy được lệnh thì dán link kho và dòng "Việc" là đủ. Với trợ lý có terminal, chỉ nói "dùng cái này" thì có lúc nó trả lời luôn mà không mở kho. Giao việc qua đêm thì nên cài skill trước.

**Trợ lý đọc trang này thì làm như sau.**

| Tình huống | Việc phải làm |
|---|---|
| Có terminal (Claude Code, OpenCode, Antigravity, Codex...) | Clone kho vào thư mục tạm, đọc `skills/word-humanizer/SKILL.md` và **làm đủ mục "CỔNG VÀO" và bước 7, kể cả khi bài ngắn**. Đặt `writing-workspace/` trong thư mục của người dùng. Bài phải nằm trong tệp ở `output/`, kèm `change-report.md`; chỉ trả lời trong chat là chưa xong. Không tự cài skill vào máy |
| Chatbot web, không chạy được lệnh | Mở [SKILL.md](https://raw.githubusercontent.com/ducthinh4477/text-skills/main/skills/word-humanizer/SKILL.md) nếu đọc được link. Trong cùng một câu trả lời: nêu tài liệu đã nhận và không mở được, hỏi tối đa 3 câu, viết bài theo mặc định, rồi kết bằng khối bên dưới |
| Có việc nhưng không có số liệu | Vẫn viết khung ra tệp, chỗ thiếu ghi `[cần bổ sung: ...]`, danh sách cần xin thêm để cuối tin. Đừng chỉ hỏi xin số liệu rồi dừng. Không bịa số, tên, trích dẫn |
| Chỉ có link, không nói việc gì | Nói ngắn kho này làm được gì và hỏi họ cần viết hay sửa gì. Chưa viết |

```text
**Trước khi gửi**
- Mình tự chọn: <người đọc, giọng, độ dài...>
- Cần bạn kiểm tra: <số tự tính, link không mở được, chỗ [cần bổ sung]>
- ⚠️ AI viết bài này, có thể sai số liệu và trích dẫn. Người gửi chịu trách nhiệm về nội dung. Nơi nhận có quy định về dùng AI thì khai báo.
```

## Cài đặt

```bash
git clone https://github.com/ducthinh4477/text-skills
mkdir -p ~/.claude/skills
cp -r text-skills/skills/* ~/.claude/skills/
```

Muốn dùng cho một dự án thì chép vào `.claude/skills/` của dự án đó. Nếu đã có skill trùng tên, lệnh trên sẽ ghi đè các tệp cùng tên.

Cần Python 3.9 trở lên, không cần cài thêm thư viện. Hai việc cần cài thêm:

- Đọc PDF: `pip install pymupdf` hoặc lệnh `pdftotext`.
- Xem trang tài liệu Word: `pip install pymupdf`, cùng với LibreOffice hoặc Docker. Không có hai thứ này thì tự xuất PDF từ Word rồi đưa vào script.
- Vẽ hình: `pip install nbconvert ipykernel matplotlib`. Không có thì trợ lý dùng bảng thay hình.

## Luật trình bày

Tài liệu trợ lý viết được chấm từ 100 điểm, cần 90 và không còn lỗi nặng mới giao.

| Luật | Trừ | Tự sửa được |
|---|---|---|
| Không có màu xanh dương trong chữ, đường kẻ | 30 | Có |
| Chữ trong hình màu đen; khối, mũi tên, cột thì có màu | 30 với chữ, 5 với khối | Không, phải vẽ lại |
| Khối trong sơ đồ không đánh số | 10 mỗi khối | Không |
| Hình không chứa tiêu đề hay lời giải thích | 15 mỗi chỗ | Không |
| Chữ, đường kẻ trong Word chỉ đen trắng | 5 mỗi chỗ | Có |
| Đoạn văn căn đều, thụt đầu dòng 1,27 cm; đề mục căn trái; danh sách không sát lề | 3 mỗi chỗ | Có |
| Bảng: hàng đầu, cột số, cột chữ ngắn căn giữa; cột chữ dài căn trái | 3 mỗi bảng | Có |
| Hình tự vẽ tạo từ [notebook mẫu](skills/word-humanizer/templates/figures.ipynb), có câu dẫn, tên hình và đoạn giải thích | 5 mỗi hình | Không |
| Bảng dùng Table Grid đơn giản | 3 mỗi bảng | Có |
| Không có chữ nghiêng cỡ nhỏ | 3 mỗi chỗ | Có |
| Không dồn ngoặc tròn | 3 mỗi chỗ | Không |

Nơi nhận có mẫu riêng thì sửa mức trừ ở mục `quy_uoc.trinh_bay` của [tệp dữ liệu](skills/word-humanizer/data/behavior-and-structure.json). Script không đọc được chữ trong ảnh chụp, nên ảnh không từ notebook vẫn phải xem bằng mắt.

## Dùng thử

Nói với trợ lý:

- "Viết lại báo cáo tháng này để gửi sếp"
- "Sửa mục 1.1 theo giọng của tôi, đây là đoạn tôi tự viết: ..."
- "Chỉnh tên hình, tên bảng cho đều, đừng đụng lề, rồi xem lại từng trang"
- "Tài liệu tham khảo của bài này có thật không?"

Trợ lý sẽ hỏi vài câu: ai đọc, họ đọc thế nào, hay hỏi vặn chỗ nào. Không muốn trả lời thì nói "mặc định", nó sẽ viết luôn và ghi rõ đã tự chọn gì. Bộ câu hỏi ở [grill-user.md](skills/word-humanizer/references/grill-user.md).

### Gửi tài liệu tham khảo rồi đi ngủ

Bạn gửi tệp, thư mục hoặc link và nói "tham khảo mấy cái này để viết". Trợ lý sẽ:

1. Cất bản sao vào `writing-workspace/<tên-việc>/`, tệp gốc không bị đụng tới.
2. Hỏi ngay trong tin nhắn đầu, kèm danh sách link không mở được. **Nán lại vài phút để trả lời,** hoặc nói "mặc định" rồi đi.
3. Chờ tối đa 5 phút, trong lúc đó vẫn đọc tài liệu. Hết giờ thì viết theo mặc định; thiếu số liệu thì để `[cần bổ sung]` chứ không bịa.
4. Giao bài kèm `change-report.md`: đã đổi gì, tự chọn gì, còn rủi ro nào.

Chatbot web không hẹn giờ được, nên nó gửi câu hỏi và bản viết theo mặc định trong cùng một câu trả lời. Cách làm cho Claude Code, OpenCode, Antigravity: [source-intake.md](skills/word-humanizer/references/source-intake.md).

Trợ lý chỉ chạy được qua đêm nếu không bị hộp xin quyền chặn lại. Hãy ngồi lại tới khi nó chạy xong các lệnh đầu tiên.

Hoặc chạy thẳng script:

```bash
cd text-skills/skills
python3 word-humanizer/scripts/check_text.py essay.docx
python3 word-humanizer/scripts/inspect_docx.py essay.docx --profile office/general
python3 word-humanizer/scripts/clean_docx.py essay.docx -o clean.docx --dash-bullets
python3 word-humanizer/scripts/format_docx.py clean.docx -o out.docx --profile office/general --scope headings,captions
python3 word-humanizer/scripts/check_style.py out.docx --profile office/general
python3 word-humanizer/scripts/render_pages.py out.docx -o pages/
python3 word-humanizer/scripts/change_report.py out.docx --original essay.docx -o change-report.md
python3 document-parser/scripts/parse_essay.py essay.docx -o output/
python3 citation-verifier/scripts/verify_citations.py output/essay_references.json
```

Mọi script chạy trên máy bạn và không sửa tệp gốc. Chỉ `verify_citations.py` gửi dữ liệu ra ngoài: nội dung các trích dẫn được gửi tới những dịch vụ tra cứu nêu trên. `workspace.py add` tải link bạn đưa, chỉ nhận địa chỉ công khai. `render_pages.py --pull` tải ảnh Docker về, không gửi tài liệu đi.

## Skill này không làm gì

- **Không hứa qua được máy dò AI,** và không chấm điểm "giống AI". Trên bộ khóa luận đã đo, cách đếm dấu hiệu báo nhầm 1,9% bài người viết và chỉ thấy 6 đến 8% bài người viết đã nhờ AI sửa. Xem [số liệu](skills/word-humanizer/references/measurements.md).
- **Không sửa tác giả, thời gian chỉnh sửa, rsid hay lịch sử tệp.** Đó là thông tin về quá trình làm bài và phải đúng với thực tế.
- **Không cố ý chèn lỗi** và không bịa trải nghiệm để bài "giống người".
- **Không thay người học.** Bạn phải hiểu và giải thích được bài của mình. Hãy xem quy định về dùng AI của trường và khai báo khi được yêu cầu.

## Dữ liệu

Dữ liệu về cách viết nằm trong một tệp: [`behavior-and-structure.json`](skills/word-humanizer/data/behavior-and-structure.json).

| Mục | Nội dung |
|---|---|
| `hanh_vi` | 11 hiệu ứng, định luật về hành vi con người, kèm nguồn, độ chắc chắn và cách dùng khi soát bài |
| `dau_hieu` | Từ ngữ, ký tự và số lần xuất hiện ở văn người, văn AI |
| `cau_truc_docx` | Dấu vết trong `.docx`, ý nghĩa và cách giải thích khác |
| `quy_uoc` | Xưng hô, khẩu ngữ, từ nối không dùng, luật trình bày và mức trừ điểm; sửa theo ý bạn |
| `phan_phoi` | Phân phối nhịp câu và tỷ lệ báo nhầm |

Mẫu lề, phông, cỡ chữ tách riêng trong [`profiles/`](skills/word-humanizer/profiles/README.md): `office/` cho cơ quan, công ty; `university/` chia theo ngành như `it/`, `management/`. Khoa hoặc công ty bạn có quy định riêng thì thêm một tệp `.json`.

Số liệu đo trên phần tiếng Việt của [FAIDSet](https://huggingface.co/datasets/ngocminhta/FAIDSet) (giấy phép MIT). Đo lại:

```bash
python3 tools/measure_signals.py --download measurement-data/
python3 tools/measure_signals.py measurement-data/ --write
```

## Cấu trúc

```
skills/<tên>/SKILL.md          hướng dẫn cho trợ lý
skills/<tên>/scripts/          mã Python
skills/<tên>/references/       tài liệu đọc khi cần
skills/word-humanizer/data/    dữ liệu về cách viết
skills/word-humanizer/templates/  notebook vẽ hình
skills/word-humanizer/profiles/
  office/                      mẫu cho cơ quan, công ty
  university/it/               mẫu theo ngành
  university/management/
tools/                         đo số liệu, sinh tài liệu
tests/                         kiểm thử, không cần mạng
```

Tên thư mục và tệp viết bằng tiếng Anh, nội dung giải thích bằng tiếng Việt.

## Phát triển

```bash
python3 -m unittest discover -s tests
python3 tools/generate_docs.py     # chạy sau khi sửa mục hanh_vi
```

`docx_reader.py` có hai bản giống nhau để mỗi skill cài riêng vẫn chạy được. Sửa một bản thì chép sang bản kia; bài kiểm thử sẽ báo nếu lệch. Đừng đưa bài làm thật vào issue hay pull request.

## Giới hạn đã biết

- Văn AI trong bộ đo là của các mô hình đời 2024-2025. Mô hình mới có thói quen khác.
- Phần văn người gồm chữ trích từ PDF, nên số dấu câu có thể cao hơn thực tế.
- `university/it/hcmute-form5` theo tài liệu Mẫu 5 của khoa. Quy định có thể đã đổi, hãy hỏi khoa trước khi nộp.
- `office/general` và `university/general` là mặc định của skill, không phải quy định của nơi nào.
- LibreOffice ngắt trang gần giống Word, không giống hẳn.
- `rubric.json` là rubric mẫu, không phải rubric của trường.

## Tham khảo

Cách tổ chức skill có tham khảo [SuperGrads/claude-skill](https://github.com/SuperGrads/claude-skill) (MIT). Mã và số liệu trong kho này được viết và đo riêng. Nguồn của từng hiệu ứng tâm lý nằm ở [writing-behaviors.md](skills/word-humanizer/references/writing-behaviors.md).

Giấy phép: [MIT](LICENSE). Thay đổi: [CHANGELOG.md](CHANGELOG.md).
