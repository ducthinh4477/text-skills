# text-skills

[![kiem-thu](https://github.com/ducthinh4477/text-skills/actions/workflows/kiem-thu.yml/badge.svg)](https://github.com/ducthinh4477/text-skills/actions/workflows/kiem-thu.yml)

Bốn skill cho Claude Code và các trợ lý đọc được định dạng `SKILL.md`, giúp sinh viên hoàn thiện tiểu luận, khóa luận tiếng Việt: sửa văn phong theo giọng của mình, soát tệp Word, kiểm tra tài liệu tham khảo và tự chấm trước khi nộp.

| Skill | Làm gì |
|---|---|
| [word-humanizer](skills/word-humanizer/SKILL.md) | Sửa văn phong, giữ nguyên số liệu; soát và dọn cấu trúc `.docx`; so với quy định trình bày |
| [document-parser](skills/document-parser/SKILL.md) | Chuyển `.docx`, `.pdf` thành Markdown có mốc trang; tách tài liệu tham khảo |
| [citation-verifier](skills/citation-verifier/SKILL.md) | Đối chiếu tài liệu tham khảo với CrossRef, DataCite, doi.org, arXiv |
| [rubric-evaluator](skills/rubric-evaluator/SKILL.md) | Chấm thử theo rubric, mỗi điểm phải có trích dẫn; gộp thành bảng CSV |

## Cài đặt

```bash
git clone https://github.com/ducthinh4477/text-skills
mkdir -p ~/.claude/skills
cp -r text-skills/skills/* ~/.claude/skills/
```

Muốn dùng cho một dự án thì chép vào `.claude/skills/` của dự án đó. Nếu đã có skill trùng tên, lệnh trên sẽ ghi đè các tệp cùng tên.

Cần Python 3.9 trở lên, không cần cài thêm thư viện. Riêng đọc PDF cần `pip install pymupdf` hoặc lệnh `pdftotext`.

## Dùng thử

Nói với trợ lý:

- "Sửa mục 1.1 theo giọng của tôi, đây là đoạn tôi tự viết: ..."
- "Kiểm tra tệp Word này trước khi nộp, theo quy định khoa CNTT"
- "Tài liệu tham khảo của bài này có thật không?"

Hoặc chạy thẳng script:

```bash
cd text-skills/skills
python3 word-humanizer/scripts/soat_van_ban.py bai.docx
python3 word-humanizer/scripts/soat_docx.py bai.docx --quy-cach hcmute-cntt-mau5
python3 word-humanizer/scripts/don_docx.py bai.docx -o bai-sach.docx --gach-dau-dong
python3 document-parser/scripts/parse_essay.py bai.docx -o ket-qua/
python3 citation-verifier/scripts/verify_citations.py ket-qua/bai_references.json
```

Mọi script chạy trên máy bạn và không sửa tệp gốc. Chỉ `verify_citations.py` dùng mạng: nó gửi nội dung các trích dẫn tới những dịch vụ tra cứu nêu trên.

## Skill này không làm gì

- **Không hứa qua được máy dò AI,** và không chấm điểm "giống AI". Trên bộ khóa luận đã đo, cách đếm dấu hiệu báo nhầm 1,9% bài người viết và chỉ thấy 6 đến 8% bài người viết đã nhờ AI sửa. Xem [số liệu](skills/word-humanizer/references/so-lieu.md).
- **Không sửa tác giả, thời gian chỉnh sửa, rsid hay lịch sử tệp.** Đó là thông tin về quá trình làm bài và phải đúng với thực tế.
- **Không cố ý chèn lỗi** và không bịa trải nghiệm để bài "giống người".
- **Không thay người học.** Bạn phải hiểu và giải thích được bài của mình. Hãy xem quy định về dùng AI của trường và khai báo khi được yêu cầu.

## Dữ liệu

Toàn bộ dữ liệu nằm trong một tệp: [`hanh-vi-cau-truc.json`](skills/word-humanizer/data/hanh-vi-cau-truc.json).

| Mục | Nội dung |
|---|---|
| `hanh_vi` | 11 hiệu ứng, định luật về hành vi con người, kèm nguồn, độ chắc chắn và cách dùng khi soát bài |
| `dau_hieu` | Từ ngữ, ký tự và số lần xuất hiện ở văn người, văn AI |
| `cau_truc_docx` | Dấu vết trong `.docx`, ý nghĩa và cách giải thích khác |
| `quy_uoc` | Xưng hô, khẩu ngữ, từ nối không dùng; sửa theo giọng của bạn |
| `trinh_bay` | Quy định lề, cỡ chữ; thêm quy định của khoa bạn ở đây |
| `phan_phoi` | Phân phối nhịp câu và tỷ lệ báo nhầm |

Số liệu đo trên phần tiếng Việt của [FAIDSet](https://huggingface.co/datasets/ngocminhta/FAIDSet) (giấy phép MIT). Đo lại:

```bash
python3 cong-cu/do_so_lieu.py --tai du-lieu-do/
python3 cong-cu/do_so_lieu.py du-lieu-do/ --ghi
```

## Cấu trúc

```
skills/<tên>/SKILL.md      hướng dẫn cho trợ lý
skills/<tên>/scripts/      mã Python
skills/<tên>/references/   tài liệu đọc khi cần
skills/word-humanizer/data/  tệp dữ liệu
cong-cu/                   đo số liệu, sinh tài liệu
tests/                     kiểm thử, không cần mạng
```

## Phát triển

```bash
python3 -m unittest discover -s tests
python3 cong-cu/sinh_tai_lieu.py     # chạy sau khi sửa mục hanh_vi
```

`docx_doc.py` có hai bản giống nhau để mỗi skill cài riêng vẫn chạy được. Sửa một bản thì chép sang bản kia; bài kiểm thử sẽ báo nếu lệch. Đừng đưa bài làm thật vào issue hay pull request.

## Giới hạn đã biết

- Văn AI trong bộ đo là của các mô hình đời 2024-2025. Mô hình mới có thói quen khác.
- Phần văn người gồm chữ trích từ PDF, nên số dấu câu có thể cao hơn thực tế.
- `hcmute-cntt-mau5` theo tài liệu Mẫu 5 của khoa. Quy định có thể đã đổi, hãy hỏi khoa trước khi nộp.
- `rubric.json` là rubric mẫu, không phải rubric của trường.

## Tham khảo

Cách tổ chức skill có tham khảo [SuperGrads/claude-skill](https://github.com/SuperGrads/claude-skill) (MIT). Mã và số liệu trong kho này được viết và đo riêng. Nguồn của từng hiệu ứng tâm lý nằm ở [hanh-vi-viet.md](skills/word-humanizer/references/hanh-vi-viet.md).

Giấy phép: [MIT](LICENSE). Thay đổi: [CHANGELOG.md](CHANGELOG.md).
