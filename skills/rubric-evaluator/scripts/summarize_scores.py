#!/usr/bin/env python3
"""Kiểm tra các tệp *_scores.json theo rubric rồi gộp thành một bảng CSV mở được bằng Excel.

  python3 summarize_scores.py output/ -o scores.csv
  python3 summarize_scores.py output/ --rubric rubric-khoa.json

Tệp sai (vượt điểm tối đa, tổng không khớp, thiếu bằng chứng) được báo và script trả mã lỗi 1.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

RUBRIC = Path(__file__).resolve().parent.parent / "references/rubric.json"


def so(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def xep_loai(diem, rubric):
    return next(x["ten"] for x in rubric["xep_loai"] if diem >= x["tu"] - 1e-9)


def kiem(d, rubric):
    """Trả về (tổng điểm, danh sách lỗi)."""
    loi, tong = [], 0.0
    cham = d.get("tieu_chi") or {}
    for c in rubric["tieu_chi"]:
        x = cham.get(c["ma"])
        if not isinstance(x, dict) or not so(x.get("diem")):
            loi.append(f"{c['ma']}: thiếu điểm")
            continue
        if not 0 <= x["diem"] <= c["toi_da"]:
            loi.append(f"{c['ma']}: {x['diem']} ngoài khoảng 0 đến {c['toi_da']}")
        bc = x.get("bang_chung") or []
        if not bc or not all(b.get("trich") and b.get("vi_tri") for b in bc):
            loi.append(f"{c['ma']}: mỗi điểm cần ít nhất một bằng chứng có 'trich' và 'vi_tri'")
        tong += x["diem"]
    loi += [f"{k}: không có trong rubric" for k in cham if k not in {c["ma"] for c in rubric["tieu_chi"]}]
    tong = round(tong, 2)
    if "tong" in d and (not so(d["tong"]) or abs(d["tong"] - tong) > 0.011):
        loi.append(f"tổng ghi {d['tong']} nhưng cộng lại là {tong}")
    return tong, loi


def an_toan(v):
    """Chặn công thức khi mở CSV bằng Excel."""
    v = str(v)
    return "'" + v if v[:1] in "=+-@\t\r" and not v.lstrip("+-").replace(".", "", 1).isdigit() else v


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("thu_muc", type=Path)
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--rubric", type=Path, default=RUBRIC)
    a = p.parse_args()
    try:
        rubric = json.loads(a.rubric.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit(f"Lỗi đọc rubric: {e}")
    tep = sorted(a.thu_muc.glob("*_scores.json"))
    if not tep:
        sys.exit(f"Không có tệp *_scores.json trong {a.thu_muc}")
    dong, hong = [], 0
    for t in tep:
        try:
            d = json.loads(t.read_text(encoding="utf-8"))
            tong, loi = kiem(d, rubric)
        except (ValueError, AttributeError, TypeError) as e:
            tong, loi, d = None, [f"không đọc được: {e}"], {}
        for x in loi:
            print(f"{t.name}: {x}", file=sys.stderr)
        if loi:
            hong += 1
            continue
        dong.append([d.get("ten_bai", t.stem[:-5]), *(d["tieu_chi"][c["ma"]]["diem"] for c in rubric["tieu_chi"]),
                     tong, xep_loai(tong, rubric), d.get("nhan_xet", "")])
    ra = a.output or a.thu_muc / "scores.csv"
    with open(ra, "w", encoding="utf-8-sig", newline="") as f:
        g = csv.writer(f)
        g.writerow(["Tên bài", *(f"{c['ten']} ({c['toi_da']})" for c in rubric["tieu_chi"]), "Tổng", "Xếp loại", "Nhận xét"])
        g.writerows([an_toan(o) for o in h] for h in dong)
    print(f"{len(dong)} bài hợp lệ, {hong} bài lỗi -> {ra}")
    sys.exit(1 if hong else 0)


if __name__ == "__main__":
    main()
