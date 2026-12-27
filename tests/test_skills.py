import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

GOC = Path(__file__).resolve().parent.parent
SK = GOC / "skills"
for x in ("word-humanizer", "document-parser", "citation-verifier", "rubric-evaluator"):
    sys.path.insert(0, str(SK / x / "scripts"))
sys.path[:0] = [str(GOC / "tests"), str(GOC / "tools")]

import clean_docx  # noqa: E402
import measure_signals  # noqa: E402
import parse_essay  # noqa: E402
import generate_docs  # noqa: E402
import inspect_docx  # noqa: E402
import check_text as sv  # noqa: E402
import summarize_scores as td  # noqa: E402
import format_docx  # noqa: E402
import render_pages  # noqa: E402
import verify_citations as vc  # noqa: E402
from docx_reader import Docx, LoiTep  # noqa: E402
from make_docx import bang, p, tao  # noqa: E402

DL = json.loads((SK / "word-humanizer/data/behavior-and-structure.json").read_text(encoding="utf-8"))


class CoTam(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name)


class Kho(unittest.TestCase):
    def test_frontmatter(self):
        for f in SK.glob("*/SKILL.md"):
            m = re.match(r"---\nname: (\S+)\ndescription: (.+)\nlicense: MIT\n---\n", f.read_text(encoding="utf-8"))
            self.assertTrue(m, f)
            self.assertEqual(m[1], f.parent.name)
            self.assertLess(len(m[2]), 1024)

    def test_tep_duoc_nhac_deu_co(self):
        for f in SK.glob("*/SKILL.md"):
            for d in re.findall(r"`?((?:scripts|references|data|profiles)/[\w./-]+\.\w+)", f.read_text(encoding="utf-8")):
                self.assertTrue((f.parent / d).exists(), f"{f}: {d}")

    def test_hai_ban_docx_reader_giong_nhau(self):
        a, b = (SK / s / "scripts/docx_reader.py" for s in ("word-humanizer", "document-parser"))
        self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_tai_lieu_sinh_ra_khop_du_lieu(self):
        self.assertEqual((SK / "word-humanizer/references/writing-behaviors.md").read_text(encoding="utf-8"), generate_docs.noi_dung())
        self.assertEqual((SK / "word-humanizer/references/measurements.md").read_text(encoding="utf-8"), measure_signals.bang_md(DL))

    def test_ten_tep_tieng_anh(self):
        tep = subprocess.run(["git", "ls-files"], cwd=GOC, capture_output=True, text=True).stdout.split("\n")
        viet = r"(?i)(^|[/_.-])(van|hanh|soat|don|tao|kiem|dau|trinh|huong|tong|cong|quy|bang|diem|mau)([/_.-])"
        self.assertEqual([t for t in tep if not t.isascii() or re.search(viet, t)], [])

    def test_lien_ket_trong_tai_lieu(self):
        for f in GOC.rglob("*.md"):
            for d in re.findall(r"\]\((?!https?:|#)([^)#]+)", f.read_text(encoding="utf-8")):
                self.assertTrue((f.parent / d).exists(), f"{f}: {d}")

    def test_moi_mau_dung_khoa(self):
        khoa = {"ten", "nguon", "le", "phong", "gian_dong", "de_muc", "than_bai", "bang", "ten_bang", "ten_hinh", "tai_lieu_tham_khao"}
        self.assertGreaterEqual(len(inspect_docx.cac_mau()), 4)
        for m in inspect_docx.cac_mau():
            q = inspect_docx.nap_mau(m)
            self.assertLessEqual(set(q), khoa, m)
            self.assertTrue(q["ten"] and q["nguon"], m)
            self.assertEqual(set(q["le"]), {"tren", "duoi", "trai", "phai"}, m)

    def test_mau_regex_hop_le(self):
        for m in DL["dau_hieu"]["muc"]:
            re.compile(m["mau"])
            self.assertIn("xac_nhan", m)


class VanBan(CoTam):
    def soat(self, *doan):
        return sv.soat([(i, t, False, False) for i, t in enumerate(doan)], DL)

    def test_tach_cau_giu_so_va_viet_tat(self):
        self.assertEqual(sv.tach_cau("Có 2.964.624 dòng. TS. Nam đo được 3,5 giây."), ["Có 2.964.624 dòng.", "TS. Nam đo được 3,5 giây."])

    def test_cam_dau_doan_va_khau_ngu(self):
        k = self.soat("Bên cạnh đó, nhóm đã đo thời gian chạy.", "Nhìn chung thì kết quả khá ổn định trong năm.")
        self.assertEqual([c["cum"] for c in k["cam_dau_doan"]], ["Bên cạnh đó"])
        self.assertEqual(k["khau_ngu"]["so_cau"], 1)

    def test_tu_lay_khong_bi_bao(self):
        self.assertEqual(self.soat("Bảng phân công công việc chạy song song.")["loi_go"], [])
        self.assertEqual(self.soat("Nhóm đã đã chạy lại toàn bộ.")["loi_go"][0]["loai"], "lặp chữ")

    def test_xung_ho_lan(self):
        self.assertEqual(set(self.soat("Nhóm đã chạy thử.", "Chúng tôi chọn mô hình này.")["xung_ho"]), {"nhóm", "chúng tôi"})

    def test_so_bi_mat(self):
        k = sv.so_voi_goc([(0, "Còn 95% và 12 bảng")], [(0, "Còn 95% và 13 bảng")])
        self.assertEqual((k["mat"], k["them"]), (["13"], ["12"]))

    def test_mot_lan_khong_vuot(self):
        self.assertFalse(self.soat("Kết quả đáng kể so với lần trước đó.")["dau_hieu"][0]["vuot"])

    def test_dong_lenh(self):
        f = self.t / "a.txt"
        f.write_text("Nhóm đã chạy thử hệ thống.\n", encoding="utf-8")
        s = str(SK / "word-humanizer/scripts/check_text.py")
        r = subprocess.run([sys.executable, s, str(f), "--json"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(json.loads(r.stdout)["so_doan"], 1)
        self.assertNotEqual(subprocess.run([sys.executable, s, str(self.t / "khong-co.docx")], capture_output=True).returncode, 0)


class TepWord(CoTam):
    def test_khong_in_ten_nguoi_tao(self):
        d = Docx(tao(self.t / "a.docx", p("x"), mo_ta="generated by python-docx"))
        t = inspect_docx.thong_tin(d)
        self.assertEqual(t["cong_cu"], ["python-docx"])
        self.assertTrue(t["co_ten_nguoi_tao"])
        self.assertNotIn("Ten Rieng", json.dumps(t))

    def test_quy_cach_dung_va_sai(self):
        q = inspect_docx.nap_mau("university/it/hcmute-form5")
        dai = "Đoạn thân bài đủ dài để kiểm tra căn lề và giãn dòng của bài viết trong tệp Word này."
        dung = tao(self.t / "a.docx", p("CHƯƠNG 1. MỞ ĐẦU", "H1"), p("1.1. Mục tiêu", "H2"), p(dai))
        self.assertEqual(inspect_docx.quy_cach(Docx(dung), q), [])
        sai = tao(self.t / "b.docx", p("Chương 1", "H1"), p(dai, rpr='<w:sz w:val="24"/>'), le=(1417, 1134, 1701, 1134))
        loi = " ".join(inspect_docx.quy_cach(Docx(sai), q))
        for x in ("lề trên 2.5", "chưa in hoa", "thân bài cỡ 12"):
            self.assertIn(x, loi)

    def test_don_chi_doi_dung_cho(self):
        a, b = self.t / "a.docx", self.t / "b.docx"
        tao(a, p("Dữ\u200b liệu 13\u00a0pt", rpr='<w:b/><w:shd w:val="clear" w:fill="F0F0F0"/>'), p("Ý một", so=1), p("Ý con", so=1, cap=1))
        k = clean_docx.don(a, b, nen=True, gach_dau_dong=True)
        self.assertEqual(k, dict(ky_tu=1, nen=1, cap_danh_sach=2))
        d = Docx(b)
        self.assertEqual(d.doan[0].chu, "Dữ liệu 13\u00a0pt")
        self.assertIsNotNone(d.doan[0].rp(d.doan[0].run[0], "b"))
        self.assertEqual([x.danh_sach()[3] for x in d.doan[1:]], ["-", "+"])
        with zipfile.ZipFile(a) as x, zipfile.ZipFile(b) as y:
            self.assertEqual(x.namelist(), y.namelist())
            for n in ("docProps/app.xml", "docProps/core.xml", "word/styles.xml"):
                self.assertEqual(x.read(n), y.read(n))

    def test_nbsp_chi_khi_yeu_cau(self):
        a = tao(self.t / "a.docx", p("13\u00a0pt"))
        clean_docx.don(a, self.t / "b.docx", nbsp=True)
        self.assertEqual(Docx(self.t / "b.docx").doan[0].chu, "13 pt")

    def test_tu_choi_tep_xau(self):
        with self.assertRaises(LoiTep):
            Docx(tao(self.t / "a.docx", p("x"), truoc='<!DOCTYPE a [<!ENTITY b "c">]>'))
        (self.t / "b.docx").write_text("không phải zip")
        with self.assertRaises(LoiTep):
            Docx(self.t / "b.docx")

    def test_khong_ghi_de_tep_goc(self):
        a = tao(self.t / "a.docx", p("x"))
        s = str(SK / "word-humanizer/scripts/clean_docx.py")
        self.assertNotEqual(subprocess.run([sys.executable, s, str(a), "-o", str(a)], capture_output=True).returncode, 0)


class DinhDang(CoTam):
    DAI = "Đoạn thân bài đủ dài để kiểm tra căn lề và giãn dòng của bài viết trong tệp Word này."
    Q = inspect_docx.nap_mau("university/general")

    def bai(self, ten="a.docx"):
        dam = '<w:rFonts w:ascii="Calibri"/><w:b/><w:color w:val="FF0000"/><w:sz w:val="22"/>'
        return tao(self.t / ten, p("Bìa cỡ khác", rpr='<w:sz w:val="40"/>'), p("CHƯƠNG 1. MỞ ĐẦU", "H1"), p("1.1. Mục tiêu", "H2"),
                   p(self.DAI, rpr='<w:sz w:val="24"/>'), p("Hình 1.1. Sơ đồ", rpr=dam), "<w:p/>", p("Bảng 1.1. Số đo", rpr=dam),
                   bang(("Tên", "Số"), ("Dòng", "12"), ("Cột", "3")), p("a", rpr='<w:rFonts w:ascii="Consolas"/>'))

    def test_dat_mau_va_giu_chu(self):
        a, b = self.bai(), self.t / "b.docx"
        truoc = a.read_bytes()
        dem, con = format_docx.chuan_hoa(a, b, self.Q)
        self.assertEqual(con, [])
        self.assertEqual(a.read_bytes(), truoc)
        x, y = Docx(a), Docx(b)
        self.assertEqual([i.chu for i in x.doan], [i.chu for i in y.doan])
        self.assertEqual(y.doan[0].co_chu(y.doan[0].run[0]), 20)  # bìa giữ nguyên
        r = y.doan[4].run[0]
        self.assertEqual(r.find(format_docx.w("rPr")).find(format_docx.w("color")).get(format_docx.w("val")), "FF0000")
        self.assertEqual(y.doan[-1].phong(y.doan[-1].run[0]), "Consolas")
        self.assertFalse(format_docx.chuan_hoa(b, None, self.Q)[0])  # chạy lần hai không còn gì để sửa
        self.assertEqual(sorted(f.name for f in self.t.iterdir()), ["a.docx", "b.docx"])

    def test_pham_vi(self):
        a, b = self.bai(), self.t / "b.docx"
        dem, _ = format_docx.chuan_hoa(a, b, self.Q, ["captions"])
        self.assertTrue(all(k.startswith(("tên hình", "tên bảng")) for k in dem), dem)
        x, y = Docx(a), Docx(b)
        for i in (0, 1, 2, 3):
            self.assertEqual(x.doan[i].co_chu(x.doan[i].run[0]), y.doan[i].co_chu(y.doan[i].run[0]))
        self.assertEqual(x.chu("word/styles.xml"), y.chu("word/styles.xml"))

    def test_mot_cap_de_muc(self):
        b = self.t / "b.docx"
        q = {**self.Q, "de_muc": {"1": {"co": 20}, "2": {"co": 15}}}
        format_docx.chuan_hoa(self.bai(), b, q, ["headings-1"])
        y = Docx(b)
        self.assertEqual([y.doan[i].co_chu(y.doan[i].run[0]) for i in (1, 2)], [20, 13])

    def test_giu_bang_tron_trang(self):
        b = self.t / "b.docx"
        format_docx.chuan_hoa(self.bai(), b, self.Q, ["table-rows"])
        x = Docx(b).chu("word/document.xml").decode()
        self.assertEqual((x.count("<w:cantSplit/>"), x.count("<w:keepNext/>")), (3, 4))

    def test_khoang_gia_tri(self):
        self.assertIsNone(inspect_docx.dich(13, [13, 14]))
        self.assertEqual((inspect_docx.dich(12, [13, 14]), inspect_docx.dich(16, [13, 14]), inspect_docx.dich(12, 13)), (13, 14, 13))

    def test_mau_khong_co(self):
        for t in ("khong-co", "../data/behavior-and-structure", "university/khong-co"):
            with self.assertRaises(LoiTep):
                inspect_docx.nap_mau(t)

    def test_dong_lenh(self):
        a, s = self.bai(), str(SK / "word-humanizer/scripts/format_docx.py")
        chay = lambda *k: subprocess.run([sys.executable, s, str(a), "--profile", "office/general", *k], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(chay("--dry-run").returncode, 0)
        self.assertEqual([f.name for f in self.t.iterdir()], ["a.docx"])
        for k in (("-o", str(a)), (), ("--dry-run", "--scope", "abc")):
            self.assertNotEqual(chay(*k).returncode, 0)


class XemTrang(CoTam):
    def test_chon_trang(self):
        self.assertEqual(render_pages.doc_trang("1-3,8,99", 10), [1, 2, 3, 8])
        for x in ("a", "50"):
            with self.assertRaises(render_pages.LoiDung):
                render_pages.doc_trang(x, 10)

    def test_thieu_cong_cu_bao_ro(self):
        with mock.patch.object(render_pages.shutil, "which", return_value=None), self.assertRaises(render_pages.LoiDung) as e:
            render_pages.ra_pdf(self.t / "a.docx", self.t / "a.pdf")
        self.assertIn("xuất PDF từ Word", str(e.exception))

    def test_ra_anh_tu_pdf(self):
        try:
            import pymupdf
        except ImportError:
            self.skipTest("không có pymupdf")
        with pymupdf.open() as d:
            for dong in ("Chapter text", "2.1. Next heading"):
                t = d.new_page()
                t.insert_text((72, 100), "Body")
                t.insert_text((72, 740), dong)
            d.new_page()
            d.new_page().insert_text((72, 100), "End")
            d.save(self.t / "a.pdf")
        k = render_pages.ra_anh(self.t / "a.pdf", self.t, None, 50)
        self.assertEqual((k["tong"], k["anh"], k["ghep"], sorted(k["xem"])), (4, 4, 1, [2, 3]))
        self.assertTrue((self.t / "page-004.png").exists() and (self.t / "contact-sheet-1.png").exists())


class DocBai(CoTam):
    def test_docx_co_bang_va_so_tu_dong(self):
        a = tao(self.t / "a.docx", p("CHƯƠNG 1. MỞ ĐẦU", "H1"), bang(("Tên", "Số"), ("Dòng", "12")),
                p("TÀI LIỆU THAM KHẢO", "H1"), p("Tác giả cũ, Đề cương đính kèm", so=2),
                p("CHƯƠNG 2. NỘI DUNG", "H1"), p("TÀI LIỆU THAM KHẢO"),
                p("A. Nguyen, Bài báo thứ nhất, 2020", so=2), p("B. Tran, Bài báo thứ hai, 2021", so=2),
                p("PHỤ LỤC"), p("Nội dung phụ lục khá dài ở đây"))
        k, muc = parse_essay.doc_docx(a)
        self.assertIn("| Tên | Số |\n|---|---|\n| Dòng | 12 |", k["than"])
        self.assertEqual([re.sub(r"^\[\d+\] ", "", m)[:8] for m in muc], ["A. Nguye", "B. Tran,"])
        self.assertTrue(all(re.match(r"\[\d+\] ", m) for m in muc))
        self.assertIn("PHỤ LỤC", k["than"])

    def test_pdf_lay_danh_muc_cuoi(self):
        trang = ["MỤC LỤC\nTài liệu tham khảo\n1", "CHƯƠNG 1. MỞ ĐẦU\nNội dung bài.\n2",
                 "TÀI LIỆU THAM KHẢO\n[1] A. Nguyen, Bài báo\ndài hai dòng, 2020.\n[2] B. Tran, Sách, 2021.\n3"]
        with mock.patch.object(parse_essay, "trang_pdf", return_value=trang), redirect_stderr(io.StringIO()):
            k, muc = parse_essay.doc_pdf(self.t / "a.pdf")
        self.assertEqual(muc, ["[1] A. Nguyen, Bài báo dài hai dòng, 2020.", "[2] B. Tran, Sách, 2021."])
        self.assertIn("<!-- TRANG 2/3 | tr. in: 2 -->", k["than"])


def may_chu(**tra):
    """Dịch vụ giả: khóa là một phần URL. Kiểm thử không gọi mạng."""
    def tai(url, lan=4):
        for k, v in tra.items():
            if k in url.replace(".", "_"):
                if isinstance(v, Exception):
                    raise v
                return v
        return 404, b""
    return tai


def cr(td, ho, nam, phu=None):
    m = {"title": [td], "author": [{"family": ho}], "issued": {"date-parts": [[nam]]}, "DOI": "10.1/x"}
    return {**m, **({"subtitle": [phu]} if phu else {})}


class TrichDan(unittest.TestCase):
    def crossref(self, *a, **k):
        return 200, json.dumps({"message": cr(*a, **k)}).encode()

    def test_doi_tro_sang_bai_khac(self):
        t = may_chu(crossref=self.crossref("A Totally Different Study", "Smith", 2020))
        r = vc.kiem('J. Doe, "Deep Learning for Taxi Demand", 2020, doi:10.1234/abc', t)
        self.assertEqual(r["status"], "PARTIALLY_INACCURATE")

    def test_doi_dung_ke_ca_thieu_phu_de(self):
        t = may_chu(crossref=self.crossref("Judgment under Uncertainty", "Tversky", 1974, phu="Biases in judgments reveal some heuristics"))
        self.assertEqual(vc.kiem('A. Tversky, "Judgment under Uncertainty", 1974, doi:10.1234/abc', t)["status"], "VERIFIED_VALID")

    def test_doi_datacite_khong_bi_goi_la_sai(self):
        a = {"data": {"attributes": {"titles": [{"title": "NYC Taxi Dataset"}], "publicationYear": 2021, "doi": "10.5281/z", "creators": [{"familyName": "Lee"}]}}}
        r = vc.kiem('K. Lee, "NYC Taxi Dataset", 2021, doi:10.5281/zenodo.1', may_chu(datacite=(200, json.dumps(a).encode())))
        self.assertEqual((r["status"], r["source"]), ("VERIFIED_VALID", "DataCite"))

    def test_doi_khong_ton_tai(self):
        t = lambda u, lan=4: (200, b'{"message":{"items":[]}}') if "query.bib" in u else (404, b"")
        self.assertEqual(vc.kiem('J. Doe, "Zebra Pottery Blockchain", 2020, doi:10.9999/x', t)["status"], "ID_NOT_FOUND")

    def test_loi_mang_khong_thanh_ket_luan(self):
        def t(u, lan=4):
            raise vc.LoiMang("HTTP 429")
        r = vc.kiem('J. Doe, "Zebra Pottery Blockchain", 2020, doi:10.9999/x', t)
        self.assertEqual(r["status"], "NEEDS_MANUAL_SEARCH")
        self.assertTrue(r["errors"])

    def test_nam_khong_lay_tu_ma_hay_ngay_truy_cap(self):
        self.assertEqual(vc.tach("[1] A. B., “Tên bài báo dài”, 2019. arXiv:2010.11929. Truy cập 5/2026")["nam"], 2019)

    def test_ten_nguoi_viet(self):
        c = vc.tach('Nguyễn Văn An, "Dự báo nhu cầu taxi", 2022')
        self.assertEqual(vc.so_khop(c, dict(tieu_de="Du bao nhu cau taxi", tac_gia=["Nguyễn"], nam=2022)), (1.0, True, True))

    def test_lien_ket(self):
        t = lambda u, lan=4: (200, b"") if "vi-du" in u else (200, b'{"message":{"items":[]}}')
        self.assertEqual(vc.kiem("Tài liệu Kafka. https://vi-du.org/kafka", t)["status"], "LINK_ALIVE")


class Diem(CoTam):
    R = json.loads((SK / "rubric-evaluator/references/rubric.json").read_text(encoding="utf-8"))

    def bai(self, **k):
        bc = [{"trich": "câu trích", "vi_tri": "Trang 1"}]
        d = {"ten_bai": "=1+1", "tieu_chi": {c["ma"]: {"diem": c["toi_da"] * 0.8, "bang_chung": bc} for c in self.R["tieu_chi"]}}
        d.update(k)
        return d

    def test_rubric_cong_du(self):
        self.assertEqual(sum(c["toi_da"] for c in self.R["tieu_chi"]), self.R["thang"])

    def test_hop_le_va_xep_loai(self):
        tong, loi = td.kiem(self.bai(tong=8.0), self.R)
        self.assertEqual((tong, loi, td.xep_loai(tong, self.R)), (8.0, [], "Giỏi"))

    def test_bat_loi(self):
        d = self.bai(tong=9)
        d["tieu_chi"]["C1"] = {"diem": 2, "bang_chung": []}
        self.assertEqual(len(td.kiem(d, self.R)[1]), 3)

    def test_csv_chan_cong_thuc(self):
        (self.t / "a_scores.json").write_text(json.dumps(self.bai()), encoding="utf-8")
        s = str(SK / "rubric-evaluator/scripts/summarize_scores.py")
        self.assertEqual(subprocess.run([sys.executable, s, str(self.t)], capture_output=True).returncode, 0)
        self.assertIn("'=1+1", (self.t / "scores.csv").read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
