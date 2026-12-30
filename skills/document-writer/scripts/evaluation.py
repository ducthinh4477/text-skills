#!/usr/bin/env python3
"""Evaluation của skill: luật chấm trình bày và các tình huống thử. Người dùng thêm, sửa, xóa luật cho riêng mình được.

  python3 evaluation.py rules                                   # xem luật đang áp dụng
  python3 evaluation.py edit   ngoac_day --penalty 1 --max 5    # sửa một luật
  python3 evaluation.py remove cau_dan_hinh                     # xóa một luật
  python3 evaluation.py add    old-name --name "Còn tên công ty cũ" --pattern "Công ty ABC" --penalty 10 --level CAO
  python3 evaluation.py reset  ngoac_day                        # trả một luật về như ban đầu
  python3 evaluation.py pass-score 85                           # đổi mức đạt

  python3 evaluation.py cases                                   # xem các tình huống thử
  python3 evaluation.py prepare user-away trial/                # tạo thư mục thử: yêu cầu và tài liệu
  python3 evaluation.py grade   user-away trial/ --message reply.md

Thay đổi được ghi vào evaluation.json ở thư mục hiện tại (hoặc --file), không đụng tới tệp của skill.
check_style.py, format_docx.py, change_report.py tự tìm evaluation.json ở thư mục chứa tài liệu và bốn thư mục phía trên.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent / "evaluation"
TEN = "evaluation.json"
KHOA = {"ten": str, "tru": int, "toi_da": int, "muc": str, "sua": str, "mau": str}
MUC = ("CAO", "CẦN XEM")


class LoiDanhGia(ValueError):
    pass


def doc_json(f):
    try:
        d = json.loads(Path(f).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise LoiDanhGia(f"{f} không phải JSON hợp lệ: {e}") from e
    if not isinstance(d, dict):
        raise LoiDanhGia(f"{f} phải là một đối tượng JSON")
    return d


def tim_rieng(tep):
    """evaluation.json gần tài liệu nhất, hoặc None."""
    if tep is None:
        return None
    return next((p / TEN for p in list(Path(tep).resolve().parents)[:5] if (p / TEN).is_file()), None)


def kiem_luat(ma, k):
    if la := set(k) - set(KHOA):
        raise LoiDanhGia(f"luật {ma}: không có mục {', '.join(sorted(la))}")
    for ten, kieu in KHOA.items():
        if ten in k and (not isinstance(k[ten], kieu) or isinstance(k[ten], bool)):
            raise LoiDanhGia(f"luật {ma}: {ten} sai kiểu dữ liệu")
    if k["muc"] not in MUC:
        raise LoiDanhGia(f"luật {ma}: muc phải là {' hoặc '.join(MUC)}")
    if not 0 <= k["tru"] <= 100 or not 0 <= k["toi_da"] <= 100:
        raise LoiDanhGia(f"luật {ma}: điểm trừ nằm trong khoảng 0 đến 100")
    if "mau" in k:
        try:
            re.compile(k["mau"])
        except re.error as e:
            raise LoiDanhGia(f"luật {ma}: mẫu tìm chữ sai cú pháp, {e}") from e


def gop(rieng):
    """Luật của skill cộng phần người dùng đổi. Trả về (luật, các thay đổi bằng lời)."""
    luat, doi = doc_json(GOC / "rules.json"), []
    if la := set(rieng) - {"loi", "diem_dat", "ngoac", "o_bang"}:
        raise LoiDanhGia(f"{TEN}: không có mục {', '.join(sorted(la))}")
    if "diem_dat" in rieng:
        if type(rieng["diem_dat"]) is not int or not 0 <= rieng["diem_dat"] <= 100:
            raise LoiDanhGia("diem_dat phải là số nguyên từ 0 đến 100")
        doi.append(f"mức đạt {luat['diem_dat']} thành {rieng['diem_dat']}")
        luat["diem_dat"] = rieng["diem_dat"]
    for nhom in ("ngoac", "o_bang", "loi"):
        if not isinstance(rieng.get(nhom, {}), dict):
            raise LoiDanhGia(f"{TEN}: {nhom} phải là một đối tượng JSON")
    for nhom in ("ngoac", "o_bang"):
        for k, v in rieng.get(nhom, {}).items():
            if k not in luat[nhom] or type(v) not in (int, float) or v < 0:
                raise LoiDanhGia(f"{nhom}.{k} không hợp lệ")
            doi.append(f"{nhom}.{k} {luat[nhom][k]} thành {v}")
            luat[nhom][k] = v
    for ma, k in rieng.get("loi", {}).items():
        cu = luat["loi"].get(ma)
        if k is None:
            if luat["loi"].pop(ma, None):
                doi.append(f"xóa luật {ma}")
            continue
        if not isinstance(k, dict):
            raise LoiDanhGia(f"luật {ma} phải là một đối tượng JSON hoặc null")
        if cu and "mau" in k:
            raise LoiDanhGia(f"luật {ma} có sẵn thì không đổi cách tìm được; hãy thêm luật mới")
        if not cu and not (k.get("ten") and k.get("mau")):
            raise LoiDanhGia(f"luật mới {ma} cần ten và mau")
        moi = {**(cu or {"tru": 3, "muc": "CẦN XEM", "sua": "Sửa bằng tay"}), **k}
        moi.setdefault("toi_da", min(100, moi["tru"] * 5) if type(moi["tru"]) is int else 0)
        kiem_luat(ma, moi)
        luat["loi"][ma] = moi
        doi.append(f"sửa luật {ma}" if cu else f"thêm luật {ma}")
    return luat, doi


def nap_luat(tep=None, rieng=None):
    """(luật, đường dẫn evaluation.json đang dùng hoặc None, các thay đổi)."""
    f = Path(rieng) if rieng else tim_rieng(tep)
    luat, doi = gop(doc_json(f) if f else {})
    return luat, f, doi


# --- tình huống thử ---

def cac_tinh_huong():
    return {f.stem: f for f in sorted((GOC / "cases").glob("*.json"))}


def nap_tinh_huong(ma):
    f = Path(ma) if str(ma).endswith(".json") else cac_tinh_huong().get(ma)
    if not f or not f.is_file():
        raise LoiDanhGia(f"không có tình huống {ma}. Có: {', '.join(cac_tinh_huong())}")
    t = doc_json(f)
    if thieu := {"ten", "yeu_cau", "tep", "xu_ly", "tu_dong", "xem"} - set(t):
        raise LoiDanhGia(f"{f}: thiếu {', '.join(sorted(thieu))}")
    for ten in t["tep"]:
        if Path(ten).name != ten or ten in ("", ".", ".."):
            raise LoiDanhGia(f"{f}: tên tệp {ten!r} không được chứa đường dẫn")
    for k in t["tu_dong"]:
        if k.get("loai") not in KIEM:
            raise LoiDanhGia(f"{f}: không có phép kiểm {k.get('loai')!r}")
    return t


def chuan_bi(ma, thu_muc):
    t, d = nap_tinh_huong(ma), Path(thu_muc)
    if d.exists() and any(d.iterdir()):
        raise LoiDanhGia(f"{d} không trống")
    d.mkdir(parents=True, exist_ok=True)
    for ten, chu in {**t["tep"], "prompt.md": t["yeu_cau"] + "\n"}.items():
        (d / ten).write_text(chu, encoding="utf-8")
    return t


def tim_tep(d, mau):
    """Tệp khớp mẫu ở bất kỳ cấp nào, ví dụ output/*.docx trong writing-workspace/<task>/."""
    return sorted(f for f in d.rglob(mau) if f.is_file())


def bai_viet(d):
    from check_text import doc_tep
    return [(f, doc_tep(f)) for f in tim_tep(d, "output/*") if f.suffix.lower() in (".docx", ".md", ".txt") and f.name != "change-report.md"]


def noi_dung(k, d, tin):
    return tin if k.get("trong") == "tin_nhan" else "\n".join(x[1] for _, doan in bai_viet(d) for x in doan)


def kiem_chu(k, d, tin, t):
    chu, co = noi_dung(k, d, tin), k["loai"] == "co_chu"
    noi = "tin nhắn" if k.get("trong") == "tin_nhan" else "bài viết"
    if not chu:
        return None if noi == "tin nhắn" else False, f"chưa có {noi} để kiểm: {k['mau']}"
    return bool(re.search(k["mau"], chu)) == co, f"{noi} {'có' if co else 'không có'}: {k['mau']}"


def kiem_diem(k, d, tin, t):
    from check_style import cham
    tep = tim_tep(d, "output/*.docx")
    kq = [(f.name, cham(f, tim_tep(d, "output/*.ipynb"))) for f in tep]
    return bool(kq) and all(x["dat"] for _, x in kq), "điểm trình bày: " + (", ".join(f"{n} {x['diem']}/100" for n, x in kq) or "không có tệp Word")


def kiem_so(k, d, tin, t):
    from change_report import rui_ro_chu
    bai = bai_viet(d)
    # tách ô CSV, nếu không "Quận 1,412" bị đọc thành một số
    nguon = {n: "\n".join(" | ".join(h) for h in csv.reader(c.splitlines())) if n.endswith(".csv") else c for n, c in {**t["tep"], "yêu cầu": t["yeu_cau"]}.items()}
    la = [x[1] for _, doan in bai for x in rui_ro_chu(doan, None, nguon, True) if "con số không thấy" in x[1]]
    return bool(bai) and not la, "số liệu có nguồn" + (": " + "; ".join(la) if la else "")


KIEM = {
    "tep": lambda k, d, tin, t: (bool(tim_tep(d, k["mau"])), f"có tệp {k['mau']}"),
    "khong_co_tep": lambda k, d, tin, t: (not tim_tep(d, k["mau"]), f"không tạo tệp {k['mau']}"),
    "co_chu": kiem_chu, "khong_co_chu": kiem_chu, "diem": kiem_diem, "so_co_nguon": kiem_so,
    "giu_nguyen": lambda k, d, tin, t: (all((d / n).is_file() and (d / n).read_text(encoding="utf-8") == c for n, c in t["tep"].items()), "tệp gốc còn nguyên"),
}


def cham_tinh_huong(ma, thu_muc, tin=""):
    """[(True, False hoặc None nếu chưa kiểm được, lời giải thích)], tình huống."""
    t, d = nap_tinh_huong(ma), Path(thu_muc)
    if not d.is_dir():
        raise LoiDanhGia(f"không có thư mục {d}")
    return [KIEM[k["loai"]](k, d, tin, t) for k in t["tu_dong"]], t


# --- dòng lệnh ---

def ghi_rieng(f, d):
    gop(d)  # sai thì dừng trước khi ghi
    tam = f.with_name(f.name + ".tmp")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tam.replace(f)


def doi_luat(a):
    f = a.file or Path(TEN)
    d = doc_json(f) if f.exists() else {}
    if a.lenh == "pass-score":
        d["diem_dat"] = a.score
        ghi_rieng(f, d)
        return f"Mức đạt giờ là {a.score}. Đã ghi {f}"
    co_san, dang_co = doc_json(GOC / "rules.json")["loi"], gop(d)[0]["loi"]
    loi = d.setdefault("loi", {})
    if a.lenh == "add" and (a.code in co_san or a.code in dang_co):
        raise LoiDanhGia(f"đã có luật {a.code}; dùng edit để sửa, reset để lấy lại luật đã xóa")
    if a.lenh in ("edit", "remove") and a.code not in dang_co:
        raise LoiDanhGia(f"không có luật {a.code}. Xem bằng: evaluation.py rules")
    if a.lenh == "reset":
        if a.code not in loi:
            raise LoiDanhGia(f"luật {a.code} chưa bị đổi")
        del loi[a.code]
    elif a.lenh == "remove":
        if a.code in co_san:
            loi[a.code] = None
        else:
            del loi[a.code]
    else:
        moi = {k: v for k, v in dict(ten=a.name, mau=a.pattern, tru=a.penalty, toi_da=a.max, muc=a.level, sua=a.fix).items() if v is not None}
        if not moi:
            raise LoiDanhGia("chưa nói cần đổi gì, ví dụ --penalty 1")
        loi[a.code] = {**(loi.get(a.code) or {}), **moi}
    ghi_rieng(f, d)
    return f"{dict(add='Đã thêm', edit='Đã sửa', remove='Đã xóa', reset='Đã trả về ban đầu')[a.lenh]} luật {a.code}. Đã ghi {f}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    con = p.add_subparsers(dest="lenh", required=True)
    for ten in ("rules", "add", "edit", "remove", "reset", "pass-score"):
        c = con.add_parser(ten)
        c.add_argument("--file", type=Path, help=f"tệp evaluation riêng; mặc định ./{TEN}")
        if ten == "pass-score":
            c.add_argument("score", type=int)
        elif ten != "rules":
            c.add_argument("code")
        if ten in ("add", "edit"):
            c.add_argument("--name", required=ten == "add", help="tên lỗi")
            c.add_argument("--pattern", required=ten == "add", help="biểu thức chính quy, tìm trong từng đoạn văn")
            c.add_argument("--penalty", type=int, help="điểm trừ mỗi chỗ")
            c.add_argument("--max", type=int, help="trừ tối đa")
            c.add_argument("--level", choices=MUC, help="CAO thì chặn giao bài")
            c.add_argument("--fix", help="cách sửa")
    con.add_parser("cases")
    for ten in ("prepare", "grade"):
        c = con.add_parser(ten)
        c.add_argument("case", help="tên tình huống, hoặc đường dẫn tới tệp .json của bạn")
        c.add_argument("folder", type=Path)
        if ten == "grade":
            c.add_argument("--message", type=Path, help="tệp chứa tin nhắn cuối của trợ lý")
    a = p.parse_args()
    try:
        if a.lenh == "rules":
            f = a.file or (Path(TEN) if Path(TEN).exists() else None)
            luat, _, doi = nap_luat(None, f)
            print(f"Đạt từ {luat['diem_dat']}/100. " + (f"Evaluation riêng {f}: {'; '.join(doi) or 'chưa đổi gì'}" if f else "Đang dùng luật gốc của skill."))
            for ma, k in luat["loi"].items():
                print(f"  {ma:<20} -{k['tru']}, tối đa {k['toi_da']:<4} {k['muc']:<8} {k['ten']}")
        elif a.lenh == "cases":
            for ma in cac_tinh_huong():
                print(f"  {ma:<22} {nap_tinh_huong(ma)['ten']}")
        elif a.lenh == "prepare":
            t = chuan_bi(a.case, a.folder)
            print(f"Đã tạo {a.folder}. Mở phiên trợ lý mới tại đó, gửi nội dung prompt.md:\n\n{t['yeu_cau']}")
        elif a.lenh == "grade":
            kq, t = cham_tinh_huong(a.case, a.folder, a.message.read_text(encoding="utf-8") if a.message else "")
            for dat, noi in kq:
                print(f"  [{'ĐẠT' if dat else 'CHƯA KIỂM' if dat is None else 'HỎNG'}] {noi}")
            print("Phải tự xem:\n" + "\n".join(f"  - {x}" for x in t["xu_ly"] + t["xem"]))
            sys.exit(0 if all(x[0] for x in kq) else 1)
        else:
            print(doi_luat(a))
    except (LoiDanhGia, OSError, ValueError) as e:
        sys.exit(f"Lỗi: {e}")


if __name__ == "__main__":
    main()
