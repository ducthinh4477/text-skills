# text-skills

[![tests](https://github.com/ducthinh4477/text-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ducthinh4477/text-skills/actions/workflows/tests.yml)
[![license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Bộ skill viết, sửa và kiểm tra văn bản tiếng Việt cho Claude Code và các trợ lý AI đọc được định dạng `SKILL.md`. Dùng cho báo cáo, email, tờ trình, biên bản, kế hoạch và tiểu luận.

## Các skill

| Skill | Chức năng |
|---|---|
| [word-humanizer](skills/word-humanizer/SKILL.md) | Viết và sửa theo người đọc và giọng của người viết, giữ nguyên số liệu; chuẩn hóa tệp Word và xem lại từng trang |
| [document-parser](skills/document-parser/SKILL.md) | Chuyển `.docx`, `.pdf` thành Markdown có mốc trang; tách tài liệu tham khảo |
| [citation-verifier](skills/citation-verifier/SKILL.md) | Đối chiếu tài liệu tham khảo với CrossRef, DataCite, doi.org, arXiv |
| [rubric-evaluator](skills/rubric-evaluator/SKILL.md) | Chấm thử theo rubric, mỗi điểm kèm trích dẫn; gộp kết quả thành CSV |

## Cài đặt

### Claude Code và trợ lý có terminal

```bash
git clone https://github.com/ducthinh4477/text-skills
mkdir -p ~/.claude/skills
cp -r text-skills/skills/* ~/.claude/skills/
```

Dùng cho một dự án thì chép vào `.claude/skills/` của dự án đó. Skill trùng tên sẽ bị ghi đè.

### Chatbot web

Chatbot mở được link GitHub, như ChatGPT: gửi link kho kèm việc cần làm và yêu cầu làm theo [web-prompt.md](web-prompt.md). Chatbot không mở được link: chép nội dung tệp đó vào khung chat, rồi viết việc cần làm vào cuối. Cả hai cách đều không chạy các script kiểm tra tệp Word.

### Yêu cầu

Cần Python 3.9 trở lên. Các chức năng sau cần cài thêm:

| Chức năng | Cần thêm |
|---|---|
| Đọc PDF | `pip install pymupdf`, hoặc lệnh `pdftotext` |
| Xem trang tài liệu Word | `pip install pymupdf`, cùng với LibreOffice hoặc Docker |
| Vẽ hình | `pip install nbconvert ipykernel matplotlib` |

## Công cụ dòng lệnh

Các script chạy được độc lập, không cần trợ lý AI. Script ghi kết quả ra tệp mới, không sửa tệp gốc.

| Script trong `word-humanizer/scripts/` | Chức năng |
|---|---|
| `check_text.py` | Soát từ ngữ, nhịp câu, so số liệu với bản gốc |
| `inspect_docx.py` | Soát cấu trúc và định dạng Word |
| `clean_docx.py` | Xóa ký tự ẩn, nền dán từ web |
| `format_docx.py` | Chuẩn hóa lề, phông, đề mục, bảng, danh sách theo mẫu |
| `check_style.py` | Chấm trình bày |
| `render_pages.py` | Đổi ra PDF và ảnh từng trang |
| `change_report.py` | Báo cáo thay đổi và rủi ro |
| `evaluation.py` | Quản lý luật chấm và tình huống thử |

```bash
cd skills/word-humanizer
python3 scripts/format_docx.py report.docx -o report-formatted.docx --profile office/general
python3 scripts/check_style.py report-formatted.docx --profile office/general
```

Thêm `--help` để xem cách dùng từng lệnh.

## Evaluation

Tiêu chí chấm và các tình huống thử nằm riêng trong [`evaluation/`](skills/word-humanizer/evaluation/README.md). Bạn đổi được cho riêng mình mà không phải sửa skill:

| Việc | Cách làm |
|---|---|
| Xem | `evaluation.py rules`, `evaluation.py cases` |
| Bổ sung | `evaluation.py add` |
| Sửa | `evaluation.py edit` |
| Xóa | `evaluation.py remove`, lấy lại bằng `reset` |
| Trao đổi | [Mở issue Evaluation](https://github.com/ducthinh4477/text-skills/issues/new?template=evaluation.yml) |

## Cấu trúc

```
AGENTS.md                      hướng dẫn cho trợ lý AI
web-prompt.md                  bản rút gọn để dán vào chatbot web
skills/<name>/
  SKILL.md                     quy trình của skill
  scripts/                     mã Python
  references/                  tài liệu đọc khi cần
skills/word-humanizer/
  data/                        dữ liệu về cách viết
  evaluation/                  luật chấm và tình huống thử
  profiles/                    mẫu lề, phông, cỡ chữ theo cơ quan, trường
  templates/                   notebook vẽ hình
tools/                         đo số liệu, sinh tài liệu
tests/                         kiểm thử, không cần mạng
```

Dữ liệu về cách viết được đo trên phần tiếng Việt của [FAIDSet](https://huggingface.co/datasets/ngocminhta/FAIDSet) (giấy phép MIT). Xem [kết quả đo](skills/word-humanizer/references/measurements.md).

## Đóng góp

- Mẫu trình bày của trường, cơ quan: thêm tệp vào [`profiles/`](skills/word-humanizer/profiles/README.md).
- Luật chấm, tình huống thử: xem [`evaluation/`](skills/word-humanizer/evaluation/README.md).
- Chạy `python3 -m unittest discover -s tests` trước khi gửi pull request.
- Đừng đưa bài làm thật hay thông tin cá nhân vào issue và pull request.

## Không chịu trách nhiệm

Phần mềm được cung cấp nguyên trạng, không kèm bảo đảm nào. Trong phạm vi pháp luật cho phép, tác giả không chịu trách nhiệm về:

- Nội dung sai do AI viết: số liệu, tên riêng, căn cứ, trích dẫn.
- Tệp bị mất hoặc hỏng. Hãy sao lưu trước khi dùng.
- Dữ liệu bạn gửi tới nhà cung cấp mô hình AI hoặc dịch vụ tra cứu trích dẫn.
- Điểm số, kỷ luật, tranh chấp bản quyền, kết quả của công cụ dò AI.

Người gửi, người nộp chịu trách nhiệm về văn bản của mình và về việc khai báo dùng AI theo quy định của nơi nhận. Đọc đầy đủ ở [DISCLAIMER.md](DISCLAIMER.md).

## Giấy phép

[MIT](LICENSE). Lịch sử thay đổi: [CHANGELOG.md](CHANGELOG.md). Cách tổ chức skill có tham khảo [SuperGrads/claude-skill](https://github.com/SuperGrads/claude-skill) (MIT).
