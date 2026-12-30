# text-skills

[![tests](https://github.com/ducthinh4477/text-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ducthinh4477/text-skills/actions/workflows/tests.yml)
[![license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Bộ skill viết, sửa và kiểm tra văn bản tiếng Việt: báo cáo, email, tờ trình, biên bản, kế hoạch, tiểu luận. Dùng được với Claude Code, Codex, Cursor và các trợ lý AI đọc định dạng `SKILL.md`.

```bash
npx skills add ducthinh4477/text-skills
```

[Danh sách skill](#danh-sách-skill-và-chức-năng) · [Bạn nhận được gì](#bạn-nhận-được-gì) · [Cài đặt](#cài-đặt) · [Dấu vết AI](#dấu-vết-ai-và-watermark) · [Đóng góp](#hướng-dẫn-đóng-góp) · [Miễn trừ trách nhiệm](#tuyên-bố-miễn-trừ-trách-nhiệm)

## Ví dụ trước và sau khi sửa

| Bản nháp | Sau khi sửa |
|---|---|
| Việc triển khai hệ thống mới đóng vai trò then chốt trong việc nâng cao hiệu quả, góp phần rút ngắn thời gian duyệt đơn từ 3 ngày xuống còn 1 ngày. | Hệ thống mới rút thời gian duyệt đơn từ 3 ngày xuống 1 ngày. |
| Trong bối cảnh lượng đơn tăng cao, chúng tôi rất tiếc phải thông báo rằng đơn hàng của quý khách sẽ được giao muộn hơn dự kiến 2 ngày. | Đơn hàng của anh chị sẽ giao muộn 2 ngày do lượng đơn tăng cao. Mong anh chị thông cảm. |
| Cuộc họp đã thảo luận sôi nổi và thống nhất nhiều giải pháp thiết thực. | Kết luận cuộc họp: [cần bổ sung: việc đã thống nhất, người phụ trách, thời hạn]. |

Số liệu giữ nguyên. Thông tin còn thiếu được đánh dấu để người viết điền.

Tệp Word cũng được chuẩn hóa. Bên trái là bản nháp, bên phải là bản đã sửa:

![Báo cáo mẫu trước và sau: đề mục xanh thành đen, chấm tròn thành gạch đầu dòng, bảng có viền và căn giữa](docs/images/before-after.png)

<details>
<summary>Báo cáo thay đổi đi kèm tệp trên</summary>

- Độ dài: 135 chữ thành 118 chữ
- Số bị mất: không
- Số thêm vào: không
- Đoạn thay đổi: 2

| Trước | Sau |
|---|---|
| Trong bối cảnh khối lượng công việc tăng cao, tổ kỹ thuật đã kiểm tra 42 máy và thay 5 máy in, góp phần nâng cao hiệu quả vận hành. | Tổ kỹ thuật đã kiểm tra 42 máy và thay 5 máy in trong tháng 9. |
| Bên cạnh đó, hệ thống đặt lịch dừng 3 lần, tổng cộng 61 phút: | Hệ thống đặt lịch dừng 3 lần, tổng cộng 61 phút: |

</details>

## Danh sách skill và chức năng

| Skill | Chức năng |
|---|---|
| [document-writer](skills/document-writer/SKILL.md) | Viết và sửa theo người đọc và giọng của người viết, giữ nguyên số liệu; chuẩn hóa tệp Word và xem lại từng trang; soát tệp Markdown, LaTeX mà không đụng tới mã, công thức |
| [document-parser](skills/document-parser/SKILL.md) | Chuyển `.docx`, `.pdf`, `.tex`, `.md` thành Markdown; tách tài liệu tham khảo |
| [citation-verifier](skills/citation-verifier/SKILL.md) | Đối chiếu tài liệu tham khảo hoặc tệp `.bib` với CrossRef, DataCite, doi.org, arXiv |
| [rubric-evaluator](skills/rubric-evaluator/SKILL.md) | Chấm thử theo rubric, mỗi điểm kèm trích dẫn; gộp kết quả thành CSV |

## Bạn nhận được gì

Việc ngắn như sửa một đoạn, viết một email thì có bài và lời nhắc ngay trong chat. Văn bản dài hoặc có tệp kèm theo thì trợ lý giao:

1. **Văn bản dùng được:** tệp mới, đã chuẩn hóa lề, phông, đề mục, bảng. Tệp gốc giữ nguyên.
2. **Lời nhắc trước khi gửi:** vài việc nên làm, kèm cách làm từng việc.
3. **Báo cáo thay đổi:** câu nào đã đổi, số nào thêm hoặc mất, trong tệp có dấu vết gì.
4. **Câu công bố dùng AI:** viết sẵn để bạn sửa và dùng khi nơi nhận yêu cầu.

## Cài đặt

### Cài cho Claude Code, Codex, Cursor

Lệnh `npx skills add` ở trên cho bạn chọn skill và công cụ cần cài. Thêm `--global` để dùng cho mọi dự án. Không có Node.js thì chép tay, ví dụ với Claude Code:

```bash
git clone https://github.com/ducthinh4477/text-skills
mkdir -p ~/.claude/skills
cp -r text-skills/skills/* ~/.claude/skills/
```

Skill trùng tên sẽ bị ghi đè.

Trợ lý thường tự chọn skill khi bạn nhờ viết hoặc sửa văn bản. Nếu nó không chọn, nhất là trên Codex hoặc khi máy có nhiều skill, hãy gọi thẳng tên: "Dùng skill document-writer, sửa email này giúp mình".

### Dùng trên chatbot web

Gửi link kho cùng việc cần làm, yêu cầu làm theo [web-prompt.md](web-prompt.md). Nếu chatbot không mở được link, chép nội dung tệp đó vào khung chat. Các script kiểm tra tệp Word chỉ chạy được trên trợ lý có terminal.

### Phần mềm cần có

Cần Python 3.9 trở lên. Các chức năng sau cần cài thêm:

| Chức năng | Cần thêm |
|---|---|
| Đọc PDF | `pip install pymupdf`, hoặc lệnh `pdftotext` |
| Xem trang tài liệu Word | `pip install pymupdf`, cùng với LibreOffice hoặc Docker. Đã xuất PDF từ Word thì chỉ cần `pymupdf` |
| Vẽ hình | `pip install nbconvert ipykernel matplotlib` |

## Chạy script không cần trợ lý AI

Các script chạy được độc lập và không sửa tệp gốc.

```bash
cd skills/document-writer
python3 scripts/format_docx.py report.docx -o report-formatted.docx --profile office/general
python3 scripts/check_style.py report-formatted.docx --profile office/general
python3 scripts/list_traces.py report-formatted.docx
```

Xem [danh sách script](skills/document-writer/scripts/README.md).

## Dấu vết AI và watermark

Bộ skill sửa cách diễn đạt và trình bày, không dùng để che việc có AI tham gia. Nhãn AI, watermark, thông tin nguồn gốc ảnh, tác giả và lịch sử chỉnh sửa trong tệp được giữ nguyên. Báo cáo cho bạn biết tệp đang có dấu vết nào, nằm ở đâu và nghĩa là gì.

Viết lại câu có thể làm mất loại watermark nằm trong câu chữ mà công cụ không nhận ra. Dự án không bảo đảm kết quả của công cụ dò AI. Chi tiết ở [DISCLAIMER.md](DISCLAIMER.md#3-dấu-vết-ai-watermark-và-thông-tin-nguồn-gốc).

## Tiêu chí chấm và tình huống thử

Hai phần này nằm riêng trong [`evaluation/`](skills/document-writer/evaluation/README.md). Bạn xem, bổ sung, sửa, xóa được cho riêng mình bằng `evaluation.py` hoặc nói thẳng với trợ lý, không phải sửa skill. Muốn trao đổi để đổi cho mọi người thì [mở issue Evaluation](https://github.com/ducthinh4477/text-skills/issues/new?template=evaluation.yml).

## Cấu trúc thư mục

```
AGENTS.md                      hướng dẫn cho trợ lý AI
web-prompt.md                  bản rút gọn cho chatbot web
skills/<name>/
  SKILL.md                     quy trình của skill
  scripts/                     mã Python
  references/                  tài liệu đọc khi cần
skills/document-writer/
  data/                        dữ liệu về cách viết
  evaluation/                  luật chấm và tình huống thử
  audiences/                   cách ứng xử với từng bên nhận văn bản
  profiles/                    mẫu lề, phông, cỡ chữ theo cơ quan, trường
  templates/                   notebook vẽ hình
docs/images/                   ảnh minh họa
tools/                         đo số liệu, sinh tài liệu
tests/                         kiểm thử, không cần mạng
```

Dữ liệu về cách viết được đo trên phần tiếng Việt của [FAIDSet](https://huggingface.co/datasets/ngocminhta/FAIDSet) (giấy phép MIT). Xem [kết quả đo](skills/document-writer/references/measurements.md).

## Hướng dẫn đóng góp

- Mẫu trình bày của trường, cơ quan: thêm tệp vào [`profiles/`](skills/document-writer/profiles/README.md).
- Cách ứng xử với một bên nhận văn bản: thêm tệp vào [`audiences/`](skills/document-writer/audiences/README.md).
- Luật chấm, tình huống thử: xem [`evaluation/`](skills/document-writer/evaluation/README.md).
- Chạy `python3 -m unittest discover -s tests` trước khi gửi pull request.
- Đừng đưa bài làm thật hay thông tin cá nhân vào issue và pull request.

## Tuyên bố miễn trừ trách nhiệm

- Người gửi, người nộp quyết định bản cuối và chịu trách nhiệm về văn bản của mình.
- AI có thể viết sai số liệu, tên riêng, căn cứ, trích dẫn. Hãy đọc lại và sao lưu tệp trước khi dùng.
- Nội dung bạn đưa vào được gửi tới nhà cung cấp mô hình AI mà bạn chọn.
- Nơi nhận hoặc pháp luật yêu cầu công bố việc dùng AI thì hãy công bố.
- Phần mềm được cung cấp nguyên trạng. Trong phạm vi pháp luật cho phép, tác giả không chịu trách nhiệm về thiệt hại phát sinh khi dùng.

Đọc đầy đủ, kèm các quy định của Việt Nam có liên quan, ở [DISCLAIMER.md](DISCLAIMER.md).

## Giấy phép và nguồn tham khảo

[MIT](LICENSE). Lịch sử thay đổi: [CHANGELOG.md](CHANGELOG.md). Cách tổ chức skill có tham khảo [SuperGrads/claude-skill](https://github.com/SuperGrads/claude-skill) (MIT).
