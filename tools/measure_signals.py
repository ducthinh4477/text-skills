#!/usr/bin/env python3
"""Đo lại số liệu trong skills/document-writer/data/behavior-and-structure.json.

Dữ liệu: ngocminhta/FAIDSet trên Hugging Face (giấy phép MIT), chỉ lấy văn bản tiếng Việt từ 60 chữ.
  python3 tools/measure_signals.py --download measurement-data/     # tải khoảng 65 MB
  python3 tools/measure_signals.py measurement-data/ --write     # đo rồi ghi vào tệp dữ liệu
Không có --write thì chỉ in kết quả.
"""
import argparse
import json
import re
import statistics as st
import sys
import urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
TEP = GOC / "skills/document-writer/data/behavior-and-structure.json"
sys.path.insert(0, str(TEP.parent.parent / "scripts"))
from check_text import nhip, tach_cau  # noqa: E402

COMMIT = "e2927dd1218b32767b212f822366c01bd406f5b3"
URL = f"https://huggingface.co/datasets/ngocminhta/FAIDSet/resolve/{COMMIT}/FAIDSet-original-format"
AI = ["gpt-text", "gemini-text", "deepseek-text", "llama-text"]
SUA = ["human---gpt-text", "human---gemini-text"]
NGUOI = "human-text"
CHU_VIET = re.compile(r"[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.I)


def tai(thu_muc):
    thu_muc.mkdir(parents=True, exist_ok=True)

    def mot(ten):
        dich = thu_muc / ten.replace("/", ".")
        if not dich.exists():
            tam = dich.with_suffix(".tam")
            urllib.request.urlretrieve(f"{URL}/{ten}", tam)
            tam.rename(dich)

    ds = [f"{n}/{p}.jsonl" for n in [NGUOI, *AI, *SUA] for p in ("train", "valid", "test")]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(mot, ds))


def doc(thu_muc, nhom, phan):
    with open(thu_muc / f"{nhom}.{phan}.jsonl", encoding="utf-8") as f:
        for dong in f:
            t = json.loads(dong)["text"]
            if len(t.split()) >= 60 and len(CHU_VIET.findall(t)) >= 0.05 * len(t):
                yield t


def do_nhom(viec):
    thu_muc, nhom, mau = viec
    mau = {k: re.compile(v, re.I if nh != "noi" else 0) for k, (v, nh) in mau.items()}
    dem, chu, bai, lech, tb = dict.fromkeys(mau, 0), 0, 0, [], []
    for t in doc(thu_muc, nhom, "train"):
        bai += 1
        chu += len(t.split())
        for k, r in mau.items():
            dem[k] += len(r.findall(t))
        n = nhip(tach_cau(t))
        if n:
            lech.append(n["do_lech"])
            tb.append(n["trung_binh"])
    return nhom, dict(bai=bai, chu=chu, dem=dem, lech=lech, tb=tb)


def bao_dong(viec):
    thu_muc, nhom, mau, moc = viec
    mau = [re.compile(v, re.I) for v in mau]
    n = ba = bon = 0
    for t in doc(thu_muc, nhom, "test"):
        so = sum(bool(r.search(t)) for r in mau)
        nh = nhip(tach_cau(t))
        so += bool(nh and nh["do_lech"] < moc)
        n += 1
        ba += so >= 3
        bon += so >= 4
    return nhom, dict(bai=n, tu_3=round(100 * ba / n, 1), tu_4=round(100 * bon / n, 1))


TEN = {"human-text": "Người viết", "gpt-text": "GPT", "gemini-text": "Gemini", "deepseek-text": "DeepSeek", "llama-text": "Llama",
       "human---gpt-text": "Người viết, GPT sửa", "human---gemini-text": "Người viết, Gemini sửa"}
XEP = {"ai_dung_nhieu": "AI dùng nhiều hơn", "nguoi_dung_nhieu": "người dùng nhiều hơn", "khong_ro": "không rõ", "qua_it_mau": "quá ít mẫu"}


def viet(x):
    return str(x).replace(".", ",")


def bang_md(d):
    """Sinh references/measurements.md để số trong tài liệu luôn khớp tệp dữ liệu."""
    pp = d["phan_phoi"]
    ra = ["# Số liệu đo", "", "Tệp này do `tools/measure_signals.py --write` sinh ra, không sửa tay.", "",
          f"Nguồn: {pp['nguon']}. Văn AI là của các mô hình đời 2024-2025, nên các con số này sẽ cũ dần. Phần văn người có chữ trích từ PDF, nên số dấu câu có thể cao hơn thực tế.", "",
          "## Nhịp câu", "", pp["cach_do"], "",
          "| Nhóm | Số bài | Độ lệch 10% thấp nhất | Ở giữa | 10% cao nhất | Chữ mỗi câu |", "|---|---|---|---|---|---|"]
    for k, t in (("nguoi", "Người viết"), ("ai", "AI viết"), ("nguoi_roi_ai_sua", "Người viết, AI sửa")):
        n = pp["nhip_cau"][k]
        ra.append(f"| {t} | {n['so_bai']} | " + " | ".join(viet(n[x]) for x in ("do_lech_10", "do_lech_giua", "do_lech_90", "chu_moi_cau")) + " |")
    ra += ["", "## Từ ngữ và ký tự", "", "Số lần trên 1.000 chữ.", "",
           "| Dấu hiệu | Người viết | AI viết | Người viết, AI sửa | AI gấp | Kết quả |", "|---|---|---|---|---|---|"]
    for m in sorted(d["dau_hieu"]["muc"], key=lambda m: -(m["so_lieu"]["ai_gap"] or 0)):
        s = m["so_lieu"]
        gap = "" if s["ai_gap"] is None or m["xac_nhan"] == "qua_it_mau" else viet(s["ai_gap"])
        ra.append(f"| {m['ten']} | {viet(s['nguoi'])} | {viet(s['ai'])} | {viet(s['nguoi_roi_ai_sua'])} | {gap} | {XEP[m['xac_nhan']]} |")
    ra += ["", "## Dùng để đoán ai viết thì sai tới đâu", "",
           "Đo trên phần test, không dùng để chọn dấu hiệu. Một bài bị báo khi có từ 3 (hoặc 4) dấu hiệu, tính cả nhịp câu quá đều.", "",
           "| Nhóm | Số bài | Từ 3 dấu hiệu | Từ 4 dấu hiệu |", "|---|---|---|---|"]
    for k, n in pp["bao_dong_phan_tram"].items():
        ra.append(f"| {TEN[k]} | {n['bai']} | {viet(n['tu_3'])}% | {viet(n['tu_4'])}% |")
    ra += ["", "Bài người viết rồi nhờ AI sửa gần như không bị phát hiện, và vẫn có bài người viết bị báo nhầm. "
           "Vì vậy skill này không đưa ra điểm \"giống AI\" và không dùng để buộc tội ai.", ""]
    return "\n".join(ra)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("thu_muc", type=Path)
    p.add_argument("--download", action="store_true", help="chỉ tải dữ liệu về thư mục")
    p.add_argument("--write", action="store_true", help="ghi kết quả vào tệp dữ liệu")
    a = p.parse_args()
    if a.download:
        return tai(a.thu_muc)
    d = json.loads(TEP.read_text(encoding="utf-8"))
    muc = d["dau_hieu"]["muc"]
    mau = {m["ma"]: (m["mau"], m["nhom"]) for m in muc}
    nhom = [NGUOI, *AI, *SUA]
    with ProcessPoolExecutor(4) as pool:
        kq = dict(pool.map(do_nhom, [(a.thu_muc, n, mau) for n in nhom]))

    def gop(ds, k):
        return 1000 * sum(kq[n]["dem"][k] for n in ds) / sum(kq[n]["chu"] for n in ds)

    for m in muc:
        ng, ai, sua = (gop(x, m["ma"]) for x in ([NGUOI], AI, SUA))
        gap = ai / ng if ng else None
        m["so_lieu"] = dict(nguoi=round(ng, 3), ai=round(ai, 3), nguoi_roi_ai_sua=round(sua, 3),
                            ai_gap=round(gap, 2) if gap is not None else None)
        it = min(kq[NGUOI]["dem"][m["ma"]], sum(kq[n]["dem"][m["ma"]] for n in AI))
        if max(kq[NGUOI]["dem"][m["ma"]], sum(kq[n]["dem"][m["ma"]] for n in AI)) < 30:
            m["xac_nhan"] = "qua_it_mau"
        elif gap is None or gap >= 3:
            m["xac_nhan"] = "ai_dung_nhieu"
        elif gap <= 1 / 1.5:
            m["xac_nhan"] = "nguoi_dung_nhieu"
        else:
            m["xac_nhan"] = "khong_ro"
        m["so_lieu"]["so_lan_it_nhat"] = it

    def phan_phoi(ds):
        lech = sorted(x for n in ds for x in kq[n]["lech"])
        tb = [x for n in ds for x in kq[n]["tb"]]
        q = st.quantiles(lech, n=10)
        return dict(so_bai=len(lech), do_lech_giua=round(st.median(lech), 3), do_lech_10=round(q[0], 3),
                    do_lech_90=round(q[8], 3), chu_moi_cau=round(st.median(tb), 1))

    pp = dict(nguoi=phan_phoi([NGUOI]), ai=phan_phoi(AI), nguoi_roi_ai_sua=phan_phoi(SUA))
    chon = [m["mau"] for m in muc if m["nhom"] == "ai" and m["xac_nhan"] == "ai_dung_nhieu"]
    moc = pp["nguoi"]["do_lech_10"]
    with ProcessPoolExecutor(4) as pool:
        bd = dict(pool.map(bao_dong, [(a.thu_muc, n, chon, moc) for n in nhom]))
    d["phan_phoi"] = dict(
        nguon=f"ngocminhta/FAIDSet, commit {COMMIT[:8]}, giấy phép MIT: đoạn khóa luận và tóm tắt bài báo tiếng Việt",
        cach_do="Độ lệch = độ lệch chuẩn của số chữ mỗi câu chia cho trung bình; chỉ tính bài từ 5 câu và 80 chữ.",
        nhip_cau=pp, bao_dong_phan_tram=bd)
    print(json.dumps(d["phan_phoi"], ensure_ascii=False, indent=1))
    for m in sorted(muc, key=lambda m: -(m["so_lieu"]["ai_gap"] or 1e9)):
        s = m["so_lieu"]
        print(f"{m['ma']:<16}{m['nhom']:<10}{s['nguoi']:>8}{s['ai']:>8}{s['nguoi_roi_ai_sua']:>8}  x{s['ai_gap']}  {m['xac_nhan']}")
    if a.write:
        TEP.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (TEP.parent.parent / "references/measurements.md").write_text(bang_md(d), encoding="utf-8")
        print("Đã ghi", TEP)


if __name__ == "__main__":
    main()
