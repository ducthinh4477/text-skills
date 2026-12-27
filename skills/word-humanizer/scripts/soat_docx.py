#!/usr/bin/env python3
"""Đọc cấu trúc bên trong .docx: thông tin tệp, run/rsid, định dạng lạ, ký tự ẩn, quy cách trình bày.

  python3 soat_docx.py bai.docx
  python3 soat_docx.py bai.docx --quy-cach hcmute-cntt-mau5

Chỉ đọc, không sửa tệp. Không dấu vết nào ở đây chứng minh được ai viết bài.
"""
import argparse
import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

from docx_doc import Docx, LoiTep, bat, gia_tri, w

DU_LIEU = Path(__file__).resolve().parent.parent / "data/hanh-vi-cau-truc.json"
AN = {"\u200b": "U+200B khoảng trắng rộng bằng không", "\u200c": "U+200C", "\u200d": "U+200D",
      "\u2060": "U+2060", "\ufeff": "U+FEFF", "\u00ad": "U+00AD gạch nối mềm", "\u00a0": "U+00A0 khoảng trắng không ngắt"}
DAU = {"\u2014": "gạch dài", "\u2013": "gạch vừa", "\u201c": "ngoặc cong", '"': "ngoặc thẳng"}
CONG_CU = r"python-docx|pandoc|aspose|docx4j|openpyxl|phpword|docx\.js|LibreOffice|Google"
CANH = {"both": "đều hai bên", "center": "giữa", "left": "trái", "right": "phải", "start": "trái", "end": "phải"}


def thong_tin(d):
    ra = {}
    app, core = d.xml("docProps/app.xml"), d.xml("docProps/core.xml")
    lay = {}
    for goc in (app, core):
        for x in (goc if goc is not None else []):
            lay[x.tag.split("}")[-1]] = (x.text or "").strip()
    for k in ("Application", "AppVersion", "TotalTime", "Words", "Pages", "revision", "created", "modified", "description"):
        if lay.get(k):
            ra[k] = lay[k]
    ra["co_ten_nguoi_tao"] = bool(lay.get("creator"))
    ra["co_ten_nguoi_sua"] = bool(lay.get("lastModifiedBy"))
    ra["cong_cu"] = sorted(set(m[0] for k in ("Application", "description", "creator", "Template")
                               for m in re.finditer(CONG_CU, lay.get(k, ""), re.I)))
    return ra


def phan_cau_truc(d):
    dai = [x for x in d.doan if len(x.chu.split()) >= 20]
    run = [sum(bool(x.chu_cua(r)) for r in x.run) for x in dai]
    cai = d.xml("word/settings.xml")
    rs = cai.find(w("rsids")) if cai is not None else None
    dung = {v for e in d.than.iter() for k, v in e.attrib.items() if k.startswith(w("rsid"))}
    phong, nen, web = Counter(), [], []
    for x in d.doan:
        for r in x.run:
            c = len(x.chu_cua(r).strip())
            if c:
                phong[x.phong(r) or "(theo chủ đề)"] += c
                g = r.find(f"{w('rPr')}/{w('shd')}")
                if g is not None and gia_tri(g, "fill", "auto").lower() not in ("auto", "ffffff") and not x.trong_bang:
                    nen.append(x.so)
        if x.chuoi and "normal (web)" in (x.chuoi[0]["ten"] or "").lower():
            web.append(x.so)
    tong = sum(phong.values()) or 1
    return dict(doan_tu_20_chu=len(dai), run_moi_doan=st.median(run) if run else None,
                doan_mot_run=sum(n == 1 for n in run), rsid_trong_settings=0 if rs is None else len(rs.findall(w("rsid"))),
                rsid_dang_dung=len(dung), phong={k: round(100 * v / tong, 1) for k, v in phong.most_common(8)},
                run_co_nen=sorted(set(nen)), kieu_web=web,
                sua_doi_chua_duyet=sum(1 for _ in d.than.iter(w("ins"))) + sum(1 for _ in d.than.iter(w("del"))),
                chu_thich=len(list(d.xml("word/comments.xml") if "word/comments.xml" in d.ten else [])))


def ky_tu(d):
    an, dau, md = {}, Counter(), []
    for x in d.doan:
        for c, ten in AN.items():
            if c in x.chu:
                m = an.setdefault(ten, dict(so_lan=0, doan=[]))
                m["so_lan"] += x.chu.count(c)
                m["doan"].append(x.so)
        for c, ten in DAU.items():
            dau[ten] += x.chu.count(c)
        if re.search(r"\*\*[^*\s][^*]*\*\*|^#{1,6} |```", x.chu):
            md.append(x.so)
    ds = Counter()
    for x in d.doan:
        n = x.danh_sach()
        if n and n[2] == "bullet" and x.chu.strip():
            k = {"\uf0b7": "•", "\uf02d": "-", "\uf0a7": "▪"}.get(n[3], n[3].strip() or "(trống)")
            ds[f"U+{ord(k):04X}" if len(k) == 1 and "\ue000" <= k <= "\uf8ff" else k] += 1
    return dict(ky_tu_an=an, dau_cau=dict(dau), markdown=md, dau_dong=dict(ds))


def quy_cach(d, q):
    loi = []
    cm = lambda v: round(int(v) / 567, 2)
    for i, s in enumerate(d.than.iter(w("sectPr")), 1):
        le, kho = s.find(w("pgMar")), s.find(w("pgSz"))
        if kho is not None and abs(min(int(kho.get(w("w"))), int(kho.get(w("h")))) - 11906) > 30:
            loi.append(f"phần {i}: khổ giấy không phải A4")
        if le is not None:
            for ten, ma in (("tren", "top"), ("duoi", "bottom"), ("trai", "left"), ("phai", "right")):
                v = cm(le.get(w(ma), "0"))
                if abs(v - q["le"][ten]) > 0.06:
                    loi.append(f"phần {i}: lề {dict(tren='trên', duoi='dưới', trai='trái', phai='phải')[ten]} {v} cm, quy định {q['le'][ten]} cm")
    gom = {}

    def them(mo_ta, x):
        gom.setdefault(mo_ta, []).append(x.so)

    # Chỉ xét từ đề mục đầu tiên, để bìa và phần mẫu ở đầu không gây báo nhầm.
    tham_khao = False
    bat_dau = next((x.so for x in d.doan if x.cap_de_muc() == 1 and x.chu.strip()), 0)
    for x in d.doan:
        r = max(x.run, key=lambda r: len(x.chu_cua(r)), default=None)
        if x.so < bat_dau or r is None or not x.chu.strip():
            continue
        cap, co, canh = x.cap_de_muc(), x.co_chu(r), gia_tri(x.pp("jc"), mac_dinh="left")
        ph, t = x.phong(r), x.chu.strip()
        if cap or re.fullmatch(r"(?i)(danh mục )?tài liệu tham khảo|references", t):
            tham_khao = bool(re.search(r"(?i)tài liệu tham khảo|references", t))
            if tham_khao and not cap:
                continue
        if ph and ph != q["phong"]:
            them(f"phông {ph}, quy định {q['phong']}", x)
        ten = ("de_muc", str(cap)) if cap else ("ten_bang",) if re.match(r"Bảng \d+(?:\.\d+)*\s*[.:]\s", t) else \
              ("tai_lieu_tham_khao",) if tham_khao else ("ten_hinh",) if re.match(r"Hình \d+(?:\.\d+)*\s*[.:]\s", t) else ("bang",) if x.trong_bang else ("than_bai",)
        if ten[0] in ("ten_bang", "ten_hinh") and len(t.split()) > 40:
            ten = ("than_bai",)
        y = q["de_muc"].get(ten[1]) if cap else q.get(ten[0])
        if not y:
            continue
        nhan = f"đề mục cấp {cap}" if cap else {"ten_bang": "tên bảng", "ten_hinh": "tên hình", "bang": "chữ trong bảng", "than_bai": "thân bài",
                                                     "tai_lieu_tham_khao": "tài liệu tham khảo"}[ten[0]]
        if "co" in y and co and co != y["co"]:
            them(f"{nhan} cỡ {co:g}, quy định {y['co']}", x)
        if y.get("dam") and not bat(x.rp(r, "b")):
            them(f"{nhan} chưa in đậm", x)
        if y.get("nghieng") and not bat(x.rp(r, "i")):
            them(f"{nhan} chưa in nghiêng", x)
        if y.get("hoa") and t != t.upper() and not bat(x.rp(r, "caps")):
            them(f"{nhan} chưa in hoa", x)
        if "can" in y and {"start": "left", "end": "right"}.get(canh, canh) != y["can"] and len(t) > 60 - 60 * bool(cap or ten[0] != "than_bai"):
            them(f"{nhan} căn {CANH.get(canh, canh)}, quy định căn {CANH[y['can']]}", x)
        if ten[0] == "than_bai" and len(t) > 60 and x.gian_dong() not in (None, q["gian_dong"]):
            them(f"giãn dòng {x.gian_dong()}, quy định {q['gian_dong']}", x)
    loi += [f"{k}: {len(v)} đoạn (số {', '.join(map(str, v[:6]))}{'...' if len(v) > 6 else ''})"
            for k, v in sorted(gom.items(), key=lambda kv: -len(kv[1]))]
    return loi


def in_ra(k, q):
    t = k["thong_tin"]
    print("THÔNG TIN TỆP")
    for a, b in (("Application", "phần mềm"), ("TotalTime", "phút mở để sửa"), ("revision", "số lần lưu"), ("Words", "số chữ Word đếm"),
                 ("created", "tạo lúc"), ("modified", "sửa lúc"), ("description", "mô tả")):
        if a in t:
            print(f"  {b}: {t[a]}")
    if t["cong_cu"]:
        print(f"  có dấu công cụ: {', '.join(t['cong_cu'])}")
    print(f"  tên người tạo: {'có' if t['co_ten_nguoi_tao'] else 'không'}; tên người sửa cuối: {'có' if t['co_ten_nguoi_sua'] else 'không'}")
    c = k["cau_truc"]
    print("\nCẤU TRÚC")
    print(f"  đoạn từ 20 chữ: {c['doan_tu_20_chu']}, trong đó {c['doan_mot_run']} đoạn chỉ có một run; trung vị {c['run_moi_doan']} run mỗi đoạn")
    print(f"  mã rsid: {c['rsid_trong_settings']} trong settings, {c['rsid_dang_dung']} đang dùng")
    print("  phông theo số chữ: " + ", ".join(f"{a} {b}%" for a, b in c["phong"].items()))
    for a, b in (("run_co_nen", "đoạn có chữ tô nền"), ("kieu_web", "đoạn dùng kiểu Normal (Web)")):
        if c[a]:
            print(f"  {b}: {', '.join(map(str, c[a][:12]))}")
    if c["sua_doi_chua_duyet"] or c["chu_thich"]:
        print(f"  CÒN {c['sua_doi_chua_duyet']} chỗ theo dõi sửa đổi, {c['chu_thich']} chú thích: xử lý trước khi nộp")
    y = k["ky_tu"]
    print("\nKÝ TỰ")
    for a, b in y["ky_tu_an"].items():
        print(f"  {a}: {b['so_lan']} lần, đoạn {', '.join(map(str, b['doan'][:10]))}")
    print("  dấu câu: " + ", ".join(f"{a} {b}" for a, b in y["dau_cau"].items()))
    print("  dấu đầu dòng: " + (", ".join(f"'{a}' {b}" for a, b in y["dau_dong"].items()) or "không có"))
    if y["markdown"]:
        print(f"  còn ký hiệu Markdown ở đoạn {', '.join(map(str, y['markdown'][:12]))}")
    if "quy_cach" in k:
        print(f"\nQUY CÁCH: {q['nguon']}")
        for x in k["quy_cach"] or ["không thấy chỗ lệch trong các mục máy kiểm được"]:
            print("  " + x)
    print("\nSố đoạn đếm từ 0. Không dấu vết nào ở trên chứng minh được ai viết bài.")


def main():
    du_lieu = json.loads(DU_LIEU.read_text(encoding="utf-8"))
    ten = [k for k in du_lieu["trinh_bay"] if k != "luu_y"]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep")
    p.add_argument("--quy-cach", choices=ten, help="so với một bộ quy định trình bày")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        d = Docx(a.tep)
        k = dict(thong_tin=thong_tin(d), cau_truc=phan_cau_truc(d), ky_tu=ky_tu(d))
        q = du_lieu["trinh_bay"].get(a.quy_cach)
        if q:
            k["quy_cach"] = quy_cach(d, q)
    except LoiTep as e:
        sys.exit(f"Lỗi: {e}")
    print(json.dumps(k, ensure_ascii=False, indent=2)) if a.json else in_ra(k, q)


if __name__ == "__main__":
    main()
