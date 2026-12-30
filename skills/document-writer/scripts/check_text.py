#!/usr/bin/env python3
"""Soát văn phong tiếng Việt: từ hay lặp, nhịp câu, khẩu ngữ, xưng hô, lỗi gõ; so số liệu với bản gốc.

  python3 check_text.py essay.docx
  python3 check_text.py edited.docx --original original.docx    # báo con số bị mất hoặc thêm
  python3 check_text.py README.md --original README-old.md       # .md, .tex: báo cả khối mã, liên kết, công thức bị đổi
  python3 check_text.py bai.txt --json

Kết quả là gợi ý để đọc lại, không phải kết luận ai viết bài.
"""
import argparse
import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

from evaluation import nap_luat
from markup_reader import doc, phan_doi

DU_LIEU = Path(__file__).resolve().parent.parent / "data/behavior-and-structure.json"
XUNG = {"nhóm em": r"\bnhóm em\b", "nhóm": r"\b[Nn]hóm(?= (?:đã|chỉ|cần|dùng|chọn|xây|sử|thực|chưa|sẽ|có thể|nhận|tự))",
        "chúng tôi": r"\b[Cc]húng tôi\b", "chúng em": r"\b[Cc]húng em\b", "ta": r"\b(?:[Cc]húng ta|ta có thể|ta thấy)\b",
        "tôi": r"(?<![Cc]húng )\b[Tt]ôi\b", "em": r"(?<!nhóm )(?<![Cc]húng )\b[Ee]m\b"}
# Từ láy và cụm lặp chữ đúng chính tả ('phân công công việc').
LAY = set("song xa xanh luôn ngày người dần từ rất mãi nho đều thường nhà chầm ngang hằng hàng vân tương chung riêng "
          "khăng đùng ầm rầm xinh hay đa năm công".split())

# Tên tệp mã, tùy chọn dòng lệnh, tên hàm, thẻ XML: người đọc không làm kỹ thuật sẽ bỏ qua cả câu.
MA_KY_THUAT = re.compile(r"[\w./-]+\.(?:py|js|ts|json|ya?ml|md|xml|sh|sql|ini|toml)\b|(?<!\S)--[a-z][\w-]+|\b\w+\(\)|\bw:\w+|\b[A-Za-z]+(?:_[A-Za-z]+)+\b")
# Hai ngưỡng dưới do skill chọn để nhắc đọc lại, không phải số đo.
NGUONG_BANG, NGUONG_MA = 0.4, 8
DOAN_DAI = 150  # số chữ một đoạn; dài hơn thì nhắc tách, không trừ điểm


def doc_tep(duong_dan, tho=False):
    """Trả về danh sách (số đoạn, chữ, là_đề_mục, trong_bảng). Tệp chữ thì số đoạn là số dòng, đếm từ 0.

    tho=True lấy mọi dòng của .md, .tex, kể cả khối mã và ghi chú ẩn, để dò dấu vết."""
    p = Path(duong_dan)
    if p.suffix.lower() == ".docx":
        from docx_reader import Docx
        return [(d.so, d.chu.strip(), d.cap_de_muc() > 0, d.trong_bang) for d in Docx(p).doan if d.chu.strip()]
    if p.suffix.lower() not in (".txt", ".md", ".tex"):
        raise ValueError(f"Chỉ đọc .docx, .txt, .md, .tex; không đọc {p.suffix or 'tệp không đuôi'}")
    chu = p.read_text(encoding="utf-8-sig")
    if p.suffix.lower() != ".txt":
        return [(i, d.strip(), False, False) for i, d in enumerate(chu.splitlines()) if d.strip()] if tho else doc(chu, p.suffix)
    ra, ma = [], False
    for i, dong in enumerate(chu.splitlines()):
        if dong.lstrip().startswith("```"):
            ma = not ma
        elif not ma and dong.strip():
            ra.append((i, dong.strip(), dong.startswith("#"), dong.lstrip().startswith("|")))
    return ra


def ngat_giua_cau(van):
    """Nhiều dòng dừng giữa câu rồi dòng sau viết tiếp: chữ chép ra từ PDF. Khi đó nhịp câu, lỗi gõ đo được đều sai."""
    lien = sum(j == i + 1 and not re.search(r"[.!?…:;]$", a) and b[:1].islower() for (i, a), (j, b) in zip(van, van[1:]))
    return len(van) >= 10 and lien >= 0.25 * len(van)


def tach_cau(chu):
    """Tách câu; không cắt ở số thập phân, viết tắt một chữ cái hay 'v.v.'."""
    chu = re.sub(r"\b(v\.v|[A-ZĐ]|TS|ThS|PGS|GS|TP|Tr|tr|et al|cs)\.", lambda m: m[0].replace(".", "\x00"), chu)
    return [c.replace("\x00", ".").strip() for c in re.split(r"(?<=[.!?…])\s+|\n+", chu) if re.search(r"\w", c)]


def nhip(cau):
    dai = [len(c.split()) for c in cau]
    if len(dai) < 5 or sum(dai) < 80:
        return None
    tb = st.mean(dai)
    return dict(so_cau=len(dai), trung_binh=round(tb, 1), ngan_nhat=min(dai), dai_nhat=max(dai),
                do_lech=round(st.pstdev(dai) / tb, 3))


def cac_so(chu):
    """Con số trong bài, chuẩn hóa dấu trừ để so hai bản."""
    chu = chu.replace("\u2212", "-").replace("\u00a0", " ")
    return Counter(re.findall(r"\d+(?:[.,:/]\d+)*%?", chu))


def so_kem_chu(chu):
    """{'6 phòng': 1, ...}: con số cùng chữ đứng ngay sau nó."""
    return Counter(" ".join(x).lower() for x in re.findall(r"(?<![\w.,:/-])(\d+(?:[.,:/]\d+)*%?)[ \u00a0]+([^\W\d_]+)", chu))


def ngoac(van, nguong):
    """Đếm cặp ngoặc tròn có chữ bên trong. Bỏ qua trích dẫn có năm, lời gọi hàm như f() và địa chỉ liên kết Markdown."""
    van = [(i, re.sub(r"\]\([^()\s]*\)", "]", t)) for i, t in van]
    dem = [(i, len([m for m in re.findall(r"\(([^()]*)\)", t) if re.search(r"\w", m) and not re.search(r"\b(?:19|20)\d\d[a-z]?$", m)])) for i, t in van]
    chuoi, lien = [], []
    for i, n in [*dem, (None, 0)]:
        if n:
            lien.append(i)
        else:
            chuoi += [lien] if len(lien) >= nguong["doan_lien_tiep"] else []
            lien = []
    so_cap, so_chu = sum(n for _, n in dem), sum(len(t.split()) for _, t in van) or 1
    mat_do = round(1000 * so_cap / so_chu, 1)
    return dict(so_cap=so_cap, tren_1000=mat_do, vuot=so_cap >= 5 and mat_do > nguong["tren_1000"], doan_day=[(i, n) for i, n in dem if n >= nguong["moi_doan"]], lien_tiep=chuoi)


def soat(doan, du_lieu, tep=None):
    qu = du_lieu["quy_uoc"]
    van = [(i, t) for i, t, de_muc, bang in doan if not de_muc and not bang]
    toan = "\n".join(t for _, t in van)
    cau = [(i, c) for i, t in van for c in tach_cau(t) if len(c.split()) > 3]
    so_chu = len(toan.split()) or 1
    kq = dict(so_doan=len(van), so_cau=len(cau), so_chu=so_chu, nhip=nhip([c for _, c in cau]))
    trong_bang = sum(len(t.replace("|", " ").split()) for _, t, _, bang in doan if bang)
    ca_bai = " ".join(t for _, t, *_ in doan)
    tong, ma = len(ca_bai.split()) or 1, Counter(MA_KY_THUAT.findall(ca_bai))
    kq["bang"] = dict(so_chu=trong_bang, ty_le=round(trong_bang / tong, 3), nhieu=tong >= 800 and trong_bang / tong > NGUONG_BANG)
    kq["ma_ky_thuat"] = dict(so_lan=sum(ma.values()), tren_1000=round(1000 * sum(ma.values()) / tong, 1), hay_gap=dict(ma.most_common(6)),
                             nhieu=sum(ma.values()) >= 10 and 1000 * sum(ma.values()) / tong > NGUONG_MA)

    kq["ngat_giua_cau"] = bool(tep) and Path(tep).suffix.lower() in (".txt", ".md") and ngat_giua_cau(van)
    kq["doan_dai"] = [(i, n) for i, t in van if (n := len(t.split())) > DOAN_DAI]

    kq["ngoac"] = ngoac([(i, t) for i, t, *_ in doan], nap_luat(tep)[0]["ngoac"])

    kq["dau_hieu"] = []
    for m in du_lieu["dau_hieu"]["muc"]:
        if m["nhom"] != "ai" or m.get("xac_nhan") != "ai_dung_nhieu":
            continue
        r = re.compile(m["mau"], re.I)
        o = [i for i, t in van for _ in r.finditer(t)]
        if not o:
            continue
        mat_do = 1000 * len(o) / so_chu
        nguoi = m["so_lieu"]["nguoi"]
        kq["dau_hieu"].append(dict(ten=m["ten"], so_lan=len(o), tren_1000=round(mat_do, 2), nguoi=nguoi,
                                   vuot=len(o) >= 2 and mat_do > 2 * nguoi, doan=sorted(set(o))[:8]))
    kq["dau_hieu"].sort(key=lambda x: (-x["vuot"], -x["tren_1000"]))

    ngu = [k.lower() for k in qu["khau_ngu"]]
    co = [(i, c) for i, c in cau if any(k in c.lower() for k in ngu)]
    kq["khau_ngu"] = dict(so_cau=len(co), ty_le=round(len(co) / max(len(cau), 1), 3), nguong=qu["nguong_khau_ngu"],
                          tung_cum={k: toan.lower().count(k) for k in ngu})
    kq["cam_dau_doan"] = [dict(doan=i, cum=k) for i, t in van for k in qu["cam_dau_doan"]
                          if t.lower().startswith(k.lower())]
    kq["xung_ho"] = {k: n for k, r in XUNG.items() if (n := len(re.findall(r, toan)))}

    loi, la_md = [], bool(tep) and Path(tep).suffix.lower() == ".md"
    for i, t in van:
        for m in re.finditer(r"\b([^\W\d_]+) \1\b", t, re.I):
            if m[1].lower() not in LAY:
                loi.append(dict(doan=i, loai="lặp chữ", cho=m[0]))
        for r, ten in ((r" {2,}", "thừa khoảng trắng"), (r"\w (?=[,;:!?](?:\s|$))|\w (?=\.(?:\s|$))", "khoảng trắng trước dấu câu"),
                       (r",,|;;|(?<!\.)\.\.(?!\.)", "lặp dấu câu"), (r"\*\*[^*\s][^*]*\*\*|(?:^|\s)#{2,}\s|```", "ký hiệu Markdown")):
            if la_md and "Markdown" in ten:  # trong tệp .md thì đó là cú pháp đúng
                continue
            for m in re.finditer(r, t):
                loi.append(dict(doan=i, loai=ten, cho=t[max(0, m.start() - 12):m.end() + 12]))
    kq["loi_go"] = loi
    dau = Counter(" ".join(c.split()[:2]).lower() for _, c in cau)
    nguong = max(4, 0.06 * len(cau))
    kq["mo_cau_lap"] = {k: n for k, n in dau.most_common(6) if n >= nguong}
    return kq


def so_voi_goc(sua, goc):
    chu_a, chu_b = ("\n".join(t for _, t, *_ in d) for d in (goc, sua))
    a, b = cac_so(chu_a), cac_so(chu_b)
    # So theo tập hợp trước: rút gọn hay nhắc lại một số không phải là lỗi.
    # Số vẫn còn ở chỗ khác nhưng một ý dùng nó có thể đã bị bỏ, như "6 phòng" mất mà dòng Tổng vẫn ghi 6.
    y_a, y_b = so_kem_chu(chu_a), so_kem_chu(chu_b)
    bot = sorted(y for y in y_a if y not in y_b and (n := y.split()[0]) in b and b[n] < a[n])
    return dict(mat=sorted(set(a) - set(b)), them=sorted(set(b) - set(a)), bot=bot,
                chu_goc=sum(len(t.split()) for _, t, *_ in goc), chu_sua=sum(len(t.split()) for _, t, *_ in sua))


def ma_doi(sua, goc):
    """Khối mã, liên kết, công thức, trích dẫn khác bản gốc. Chỉ so được khi hai tệp cùng là .md hoặc cùng là .tex."""
    s, g = Path(sua), Path(goc)
    if s.suffix.lower() != g.suffix.lower() or s.suffix.lower() not in (".md", ".tex"):
        return []
    return phan_doi(*(f.read_text(encoding="utf-8-sig") for f in (g, s)), s.suffix)


def ke_ma_doi(x, n=3):
    """'liên kết, ảnh: mất a, b; thêm c'."""
    loai, mat, them = x
    cat = lambda ds: ", ".join(f"`{c[:60]}{'...' if len(c) > 60 else ''}`" for c in (" ".join(d.split()) for d in ds[:n])) + (f" và {len(ds) - n} chỗ nữa" if len(ds) > n else "")
    return f"{loai}: " + "; ".join(f"{t} {cat(d)}" for t, d in (("mất", mat), ("thêm", them)) if d)


def in_ra(k, pp):
    print(f"{k['so_doan']} đoạn, {k['so_cau']} câu, {k['so_chu']} chữ (không tính đề mục và bảng)")
    if k["ngat_giua_cau"]:
        print("\nNhiều dòng bị ngắt giữa câu, thường gặp khi chép chữ từ PDF. Nhịp câu, lỗi gõ và số đoạn bên dưới không đáng tin."
              "\n  Soát tệp gốc, hoặc nối các dòng lại thành đoạn rồi soát lại.")
    n = k["nhip"]
    if n:
        ng = pp["nhip_cau"]["nguoi"]
        print(f"\nNhịp câu: ngắn nhất {n['ngan_nhat']}, trung bình {n['trung_binh']}, dài nhất {n['dai_nhat']} chữ; "
              f"độ lệch {n['do_lech']} (người viết thường {ng['do_lech_10']} đến {ng['do_lech_90']})")
        if n["do_lech"] < ng["do_lech_10"]:
            print("  Câu dài đều nhau. Gộp vài ý dính nhau và tách vài ý rời, đừng chặt đều mọi câu.")
    if k["doan_dai"]:
        print(f"\nĐoạn dài trên {DOAN_DAI} chữ: " + ", ".join(f"đoạn {i} ({n} chữ)" for i, n in k["doan_dai"][:8]) + ".\n  Có nhiều ý thì tách, mỗi đoạn một ý.")
    if k["bang"]["nhieu"]:
        print(f"\nBảng chứa {100 * k['bang']['ty_le']:.0f}% số chữ. Bảng để tra số và so sánh; giải thích, lập luận thì viết thành đoạn.")
    if k["ma_ky_thuat"]["nhieu"]:
        m = k["ma_ky_thuat"]
        print(f"\nTên tệp, lệnh, mã: {m['so_lan']} lần, {m['tren_1000']}/1.000 chữ ({', '.join(m['hay_gap'])})."
              "\n  Người đọc không làm kỹ thuật thì gọi bằng tên việc, đưa mã vào phụ lục. Người đọc là kỹ thuật thì bỏ qua.")
    g = k["ngoac"]
    if g["vuot"] or g["doan_day"] or g["lien_tiep"]:
        print(f"\nNgoặc tròn: {g['so_cap']} cặp, {g['tren_1000']}/1.000 chữ"
              + (f"; dồn nhiều ở đoạn {', '.join(str(i) for i, _ in g['doan_day'][:8])}" if g["doan_day"] else "")
              + (f"; liền nhau từ đoạn {', '.join(str(c[0]) for c in g['lien_tiep'][:8])}" if g["lien_tiep"] else "")
              + ".\n  Đưa ý trong ngoặc vào câu, tách câu mới, hoặc bỏ.")
    print("\nTừ AI hay dùng (dấu ! là nhiều hơn 2 lần mức người viết):")
    for d in k["dau_hieu"] or []:
        print(f"  {'!' if d['vuot'] else ' '} {d['ten']}: {d['so_lan']} lần, {d['tren_1000']}/1.000 chữ "
              f"(người {d['nguoi']}); đoạn {', '.join(map(str, d['doan']))}")
    if not k["dau_hieu"]:
        print("  không thấy")
    kn = k["khau_ngu"]
    print(f"\nKhẩu ngữ: {kn['so_cau']} câu, {100 * kn['ty_le']:.1f}%"
          + (f"; VƯỢT mức {100 * kn['nguong']:.0f}%" if kn["ty_le"] > kn["nguong"] else ""))
    if k["cam_dau_doan"]:
        print("Cụm bị cấm ở đầu đoạn: " + "; ".join(f"đoạn {c['doan']} '{c['cum']}'" for c in k["cam_dau_doan"]))
    if len(k["xung_ho"]) > 1:
        print("Xưng hô chưa thống nhất: " + ", ".join(f"{a} {b}" for a, b in k["xung_ho"].items()))
    if k["mo_cau_lap"]:
        print("Hay mở câu bằng: " + ", ".join(f"'{a}' {b}" for a, b in k["mo_cau_lap"].items()))
    if k["loi_go"]:
        print(f"\nLỗi gõ ({len(k['loi_go'])}):")
        for x in k["loi_go"][:20]:
            print(f"  đoạn {x['doan']}, {x['loai']}: {x['cho']!r}")
    if "so_voi_goc" in k:
        s = k["so_voi_goc"]
        print(f"\nSo với bản gốc: {s['chu_goc']} chữ thành {s['chu_sua']} chữ")
        print("  Số bị mất: " + (", ".join(s["mat"]) or "không"))
        print("  Số thêm vào: " + (", ".join(s["them"]) or "không"))
        if s["bot"]:
            print("  Không còn thấy, dù số đó vẫn có ở chỗ khác: " + ", ".join(s["bot"][:15]) + ". Xem có ý nào bị bỏ không.")
        for x in k.get("ma_doi", []):
            print("  Đổi " + ke_ma_doi(x))
    print("\nĐây là gợi ý để đọc lại, không phải kết luận ai viết bài.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep")
    p.add_argument("--original", help="bản gốc để so số liệu")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    du_lieu = json.loads(DU_LIEU.read_text(encoding="utf-8"))
    try:
        doan = doc_tep(a.tep)
        k = soat(doan, du_lieu, a.tep)
        if a.original:
            k["so_voi_goc"] = so_voi_goc(doan, doc_tep(a.original))
            k["ma_doi"] = ma_doi(a.tep, a.original)
    except Exception as e:  # tệp hỏng, sai đuôi, không có quyền đọc
        sys.exit(f"Lỗi: {e}")
    print(json.dumps(k, ensure_ascii=False, indent=2)) if a.json else in_ra(k, du_lieu["phan_phoi"])


if __name__ == "__main__":
    main()
