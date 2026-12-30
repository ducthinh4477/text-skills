#!/usr/bin/env python3
"""Chuẩn hóa định dạng .docx theo một mẫu trong profiles/, ghi ra tệp mới. Không đổi chữ, hình, số liệu; riêng chấm tròn gõ tay thành dấu gạch.

  python3 format_docx.py report.docx -o out.docx --profile office/general
  python3 format_docx.py essay.docx -o out.docx --profile university/general --scope headings-2,captions,table-rows
  python3 format_docx.py essay.docx --profile university/general --dry-run     # chỉ liệt kê, không ghi

--scope chọn phần được phép sửa, cách nhau bằng dấu phẩy:
  margins       lề trang                     captions     tên hình, tên bảng
  font          phông chữ                    tables       cỡ chữ trong bảng
  headings      mọi đề mục                   table-rows   không cắt hàng, giữ bảng ngắn, câu dẫn, hình cùng trang
  headings-2    chỉ đề mục cấp 2 (1-9)       body         thân bài: cỡ, căn lề, giãn dòng
  references    tài liệu tham khảo          black-white  chữ, đường kẻ về đen, bỏ tô nền (cả bìa, đầu trang, chân trang)
  table-grid    bảng về Table Grid trơn      italics      chữ nghiêng nhỏ hơn thân bài thành chữ đứng
  cell-align    căn ô bảng theo loại dữ liệu indent       thụt đầu dòng, danh sách không sát lề, hình căn giữa
  bullets       chấm tròn, ô vuông đầu dòng thành - (cấp 1) và + (cấp 2)
Mặc định là tất cả. Phần không chọn được giữ nguyên từng byte. Bìa (trước đề mục cấp 1 đầu tiên) chỉ chịu tác động của lề trang,
black-white, table-grid và italics.
"""
import argparse
import html
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.parsers import expat

from check_style import PHAN_CHU, bang_lech, cac_phan, co_than, dinh_bang, het_bia, la_nghieng_nho, lech_dem, lech_o, ma_luoi, o_can_giua
from clean_docx import gach
from docx_reader import Docx, LoiTep, bat, gia_tri, w
from evaluation import nap_luat
from inspect_docx import CHU_KY, DON_CACH, TEN_LE, TEN_LOAI, co_hinh, dich, khung_hien, la_bo_cuc, doi_dau_go_tay, lech_doan, nap_mau, phan_loai, quy_cach

PHAM_VI = ("margins", "font", "headings", "captions", "tables", "table-rows", "body", "references", "black-white", "table-grid", "italics", "cell-align", "indent", "bullets")
PHAN = {"ten_bang": "captions", "ten_hinh": "captions", "bang": "tables", "than_bai": "body", "tai_lieu_tham_khao": "references"}
HANG_GIU = 30  # bảng dài hơn mức này thì cho sang trang, chỉ lặp hàng đầu
RPR = ("rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color "
       "spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath rPrChange").split()
PPR = ("pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku "
       "wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents "
       "suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange").split()

TBLPR = ("tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout "
         "tblCellMar tblLook tblCaption tblDescription tblPrChange").split()
TCPR = "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark".split()
TEN_LECH = {"thut": "thân bài: thụt đầu dòng", "danh_sach": "danh sách: lùi vào giữa khoảng tab", "cau_dan": "câu dẫn một dòng: sát lề, danh sách lùi vào bên dưới", "hinh": "hình: căn giữa", "ten": "tên hình, tên bảng: bỏ thụt để vào giữa"}
TABLE_GRID = ('<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:uiPriority w:val="39"/><w:pPr><w:spacing w:after="0" w:line="240" '
              'w:lineRule="auto"/></w:pPr><w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblBorders>'
              + "".join(f'<w:{c} w:val="single" w:sz="4" w:space="0" w:color="auto"/>' for c in ("top", "left", "bottom", "right", "insideH", "insideV"))
              + '</w:tblBorders><w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/>'
              '<w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>').encode()


CANH_BANG = ("top", "left", "bottom", "right", "insideH", "insideV")
KHONG_VIEN = "<w:tblBorders>" + "".join(f'<w:{c} w:val="nil"/>' for c in CANH_BANG) + "</w:tblBorders>"


class Nut:
    __slots__ = ("ten", "a", "dau", "than", "cuoi", "het", "con", "cha")

    def __init__(self, ten, a, dau, cha):
        self.ten, self.a, self.dau, self.cha, self.con = ten, a, dau, cha, []

    def tim(self, ten):
        return next((c for c in self.con if c.ten == ten), None)

    def duyet(self, ten):
        for c in self.con:
            if c.ten == ten:
                yield c
            yield from c.duyet(ten)


def cay(b):
    """Cây thẻ kèm vị trí byte, để sửa đúng chỗ mà không phải ghi lại cả tệp XML."""
    p = expat.ParserCreate()
    goc = Nut("", {}, 0, None)
    dang = [goc]
    cho = []  # thẻ vừa mở, chờ biết vị trí bắt đầu phần thân

    def vi_tri():
        while cho:
            cho.pop().than = p.CurrentByteIndex

    def mo(ten, a):
        vi_tri()
        n = Nut(ten, a, p.CurrentByteIndex, dang[-1])
        dang[-1].con.append(n)
        dang.append(n)
        cho.append(n)

    def dong(_):
        n = dang.pop()
        i = p.CurrentByteIndex
        if cho and cho[-1] is n:
            cho.pop()
            if b[i - 2:i] == b"/>":  # thẻ tự đóng: expat báo đóng ngay sau thẻ
                n.than = n.cuoi = n.het = i
                return
            n.than = i
        n.cuoi, n.het = i, b.index(b">", i) + 1

    p.StartElementHandler, p.EndElementHandler = mo, dong
    p.CharacterDataHandler = lambda _: vi_tri()
    p.Parse(b, True)
    return goc


class Sua:
    """Gom các chỗ sửa trên một phần XML rồi áp một lượt."""

    def __init__(self, b):
        self.b, self.goc, self.dat, self.chu = b, cay(b), {}, []
        if b'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"' not in b:
            raise LoiTep("tệp dùng tiền tố XML lạ, không tự sửa được. Mở bằng Word rồi lưu lại thành .docx")

    def them(self, nut, hop, ten, moi):
        """Đặt thuộc tính `ten` trong hộp `hop` (w:pPr, w:rPr, w:trPr) của `nut`; moi = None là xóa."""
        self.dat.setdefault((id(nut), hop), (nut, hop, {}))[2][ten] = moi

    def ap(self):
        sua = list(self.chu)  # các chỗ đổi chữ: (từ byte, tới byte, nội dung mới)
        for nut, hop, tt in self.dat.values():
            h = nut.tim("w:" + hop)
            thu_tu = {"rPr": RPR, "pPr": PPR, "tblPr": TBLPR, "tcPr": TCPR}.get(hop)
            con = [(c.ten[2:] if c.ten.startswith("w:") else c.ten, self.b[c.dau:c.het]) for c in h.con] if h else []
            for ten, moi in tt.items():
                con = [(t, x) for t, x in con if t != ten]
                if moi is not None:
                    i = len(con)
                    if thu_tu:
                        hang = {t: k for k, t in enumerate(thu_tu)}
                        i = next((k for k, (t, _) in enumerate(con) if hang.get(t, 999) > hang[ten]), len(con))
                    con.insert(i, (ten, moi.encode()))
            trong = b"".join(x for _, x in con)
            if h:
                sua.append((h.dau, h.het, f"<w:{hop}>".encode() + trong + f"</w:{hop}>".encode()))
            elif trong:
                moi = f"<w:{hop}>".encode() + trong + f"</w:{hop}>".encode()
                truoc = nut.tim("w:tblPrEx") if hop == "trPr" else None
                if nut.than == nut.het:  # thẻ tự đóng, ví dụ <w:p/>
                    dau = self.b[nut.dau:nut.het]
                    sua.append((nut.dau, nut.het, dau[:-2].rstrip() + b">" + moi + f"</{nut.ten}>".encode()))
                else:
                    i = truoc.het if truoc else nut.than
                    sua.append((i, i, moi))
        b = self.b
        for d, h, moi in sorted(sua, key=lambda s: s[:2], reverse=True):
            b = b[:d] + moi + b[h:]
        return b


def cac_nut(goc, ten):
    """Các thẻ theo đúng thứ tự docx_reader đọc (bỏ mc:Fallback), để ghép được theo số thứ tự."""
    for c in goc.con:
        if c.ten == "mc:Fallback":
            continue
        if c.ten == ten:
            yield c
        yield from cac_nut(c, ten)


def cac_run(p):
    for c in p.con:
        if c.ten in ("w:p", "w:del", "w:moveFrom", "mc:Fallback"):
            continue
        if c.ten == "w:r":
            yield c
        else:
            yield from cac_run(c)


def chon(loai, cap, pv):
    if cap:
        return "headings" in pv or f"headings-{cap}" in pv
    return PHAN.get(loai) in pv


def bat_tat(ten, co):
    return f"<w:{ten}/>" if co else f'<w:{ten} w:val="0"/>'


def sua_kieu(d, q, pv, b):
    """Đề mục: sửa ngay trong kiểu, để đề mục thêm sau này cũng đúng."""
    s, dem = Sua(b), Counter()
    ma = {}
    for x, _, cap, _ in phan_loai(d):
        if cap and chon("de_muc", cap, pv) and x.kieu and str(cap) in q.get("de_muc", {}):
            ma.setdefault(x.kieu, cap)
    for k in s.goc.duyet("w:style"):
        cap = ma.get(k.a.get("w:styleId"))
        if not cap:
            continue
        y, chuoi = q["de_muc"][str(cap)], d.chuoi_kieu(k.a["w:styleId"])

        def co_san(hop, ten):
            return next((g[hop].find(w(ten)) for g in chuoi if g[hop] is not None and g[hop].find(w(ten)) is not None), None)
        sz = gia_tri(co_san("rPr", "sz"))
        moi = dich(float(sz) / 2, y["co"]) if sz and "co" in y else None
        if moi is not None:
            for t in ("sz", "szCs"):
                s.them(k, "rPr", t, f'<w:{t} w:val="{int(moi * 2)}"/>')
            dem[f"kiểu đề mục cấp {cap}: cỡ {float(sz) / 2:g} thành {moi:g}"] += 1
        for khoa, ten in (("dam", "b"), ("nghieng", "i")):
            if khoa in y and bool(bat(co_san("rPr", ten))) != y[khoa]:
                s.them(k, "rPr", ten, bat_tat(ten, y[khoa]))
                s.them(k, "rPr", ten + "Cs", bat_tat(ten + "Cs", y[khoa]))
                dem[f"kiểu đề mục cấp {cap}: {'đậm' if ten == 'b' else 'nghiêng'} {'bật' if y[khoa] else 'tắt'}"] += 1
    # w:style xếp pPr rồi rPr sau các thẻ khác; chỉ sửa kiểu đã có rPr, còn lại sửa thẳng ở đoạn.
    s.dat = {k: v for k, v in s.dat.items() if v[0].tim("w:rPr")}
    return (s.ap(), dem) if s.dat else (b, Counter())


def sua_than(d, q, pv, b):
    s, dem = Sua(b), Counter()
    P = list(cac_nut(s.goc, "w:p"))
    if len(P) != len(d.doan):
        raise LoiTep("không ghép được đoạn văn với XML, dừng để khỏi sửa nhầm")
    if "margins" in pv:
        for x in s.goc.duyet("w:pgMar"):
            the = b[x.dau:x.het].decode()
            for ten, ma, nhan in TEN_LE:
                v = int(x.a.get(f"w:{ma}", "0")) / 567
                moi = dich(v, q["le"][ten], 0.06)
                if moi is not None:
                    the = re.sub(rf'w:{ma}="[^"]*"', f'w:{ma}="{round(moi * 567)}"', the)
                    dem[f"lề {nhan} {v:.2f} thành {moi:g} cm"] += 1
            if the.encode() != b[x.dau:x.het]:
                s.dat[(id(x), "le")] = None
                x.a["moi"] = the
    for x, loai, cap, _ in phan_loai(d):
        p, y = P[x.so], (q.get("de_muc", {}).get(str(cap)) if cap else q.get(loai)) or {}
        nhan = f"đề mục cấp {cap}" if cap else TEN_LOAI.get(loai, "")
        duoc = bool(y) and chon(loai, cap, pv)
        for r, nr in zip(x.run, cac_run(p)):
            if not x.chu_cua(r).strip():
                continue
            ph, co = x.phong(r), x.co_chu(r)
            if "font" in pv and ph and ph != q["phong"] and not re.search(DON_CACH, ph):
                f = q["phong"]
                s.them(nr, "rPr", "rFonts", f'<w:rFonts w:ascii="{f}" w:hAnsi="{f}" w:eastAsia="{f}" w:cs="{f}"/>')
                dem[f"phông {ph} thành {f}"] += 1
            if not duoc:
                continue
            moi = dich(co, y["co"]) if co and "co" in y else None
            if moi is not None:
                for t in ("sz", "szCs"):
                    s.them(nr, "rPr", t, f'<w:{t} w:val="{int(moi * 2)}"/>')
                dem[f"{nhan}: cỡ {co:g} thành {moi:g}"] += 1
            for khoa, ten in (("dam", "b"), ("nghieng", "i")):
                if khoa in y and bool(bat(x.rp(r, ten))) != y[khoa]:
                    s.them(nr, "rPr", ten, bat_tat(ten, y[khoa]))
                    s.them(nr, "rPr", ten + "Cs", bat_tat(ten + "Cs", y[khoa]))
                    dem[f"{nhan}: {'đậm' if ten == 'b' else 'nghiêng'} {'bật' if y[khoa] else 'tắt'}"] += 1
            if y.get("hoa") and not bat(x.rp(r, "caps")) and x.chu != x.chu.upper():
                s.them(nr, "rPr", "caps", "<w:caps/>")
                dem[f"{nhan}: in hoa"] += 1
        if not duoc:
            continue
        canh = gia_tri(x.pp("jc"), mac_dinh="left")
        if "can" in y and {"start": "left", "end": "right"}.get(canh, canh) != y["can"] and (loai != "than_bai" or len(x.chu.strip()) > 60):
            s.them(p, "pPr", "jc", f'<w:jc w:val="{y["can"]}"/>')
            dem[f"{nhan}: căn lề"] += 1
        g = x.gian_dong()
        moi = dich(g, q["gian_dong"]) if loai == "than_bai" and g is not None and "gian_dong" in q else None
        if loai == "bang" and g is not None and g > y.get("gian_dong", g) + 0.15:
            moi = y["gian_dong"]  # bảng giãn dòng như thân bài thì chữ rời rạc và hàng cao gấp rưỡi
        if moi is not None:
            pp = p.tim("w:pPr")
            cu = pp.tim("w:spacing") if pp else None
            a = {k: v for k, v in (cu.a if cu else {}).items() if k not in ("w:line", "w:lineRule")}
            a.update({"w:line": str(round(moi * 240)), "w:lineRule": "auto"})
            s.them(p, "pPr", "spacing", "<w:spacing " + " ".join(f'{k}="{v}"' for k, v in a.items()) + "/>")
            dem[f"{nhan}: giãn dòng {g:g} thành {moi:g}"] += 1
        if loai == "ten_bang" and "table-rows" in pv and not bat(x.pp("keepNext")):
            s.them(p, "pPr", "keepNext", "<w:keepNext/>")
            dem["tên bảng: giữ cùng trang với bảng"] += 1
    if "table-rows" in pv:
        sua_bang(d, s, P, dem)
        bia = het_bia(d)
        for x, sau in zip(d.doan, d.doan[1:]):
            dan = x.chu.strip().endswith(":") and (co_hinh(sau) or sau.danh_sach())
            if x.so >= bia and not x.trong_bang and not sau.trong_bang and (dan or co_hinh(x)) and not bat(x.pp("keepNext")):
                s.them(P[x.so], "pPr", "keepNext", "<w:keepNext/>")
                dem["câu dẫn, hình: giữ cùng trang với phần sau"] += 1
    b2 = None
    le = [x for x in s.goc.duyet("w:pgMar") if "moi" in x.a]
    s.dat = {k: v for k, v in s.dat.items() if v}
    if le:  # lề nằm ngoài các hộp thuộc tính nên áp riêng, sau cùng, theo vị trí đã dịch
        b2 = s.ap()
        cu = [b[x.dau:x.het] for x in s.goc.duyet("w:pgMar")]
        moi = [x.a["moi"].encode() if "moi" in x.a else b[x.dau:x.het] for x in s.goc.duyet("w:pgMar")]
        manh, i = [], 0
        for c, m in zip(cu, moi):
            j = b2.index(c, i)
            manh += [b2[i:j], m]
            i = j + len(c)
        b2 = b"".join(manh) + b2[i:]
    return b2 if b2 is not None else s.ap(), dem


def sua_bang(d, s, P, dem):
    bat_dau = het_bia(d)
    so = {id(p): i for i, p in enumerate(P)}
    for t in s.goc.duyet("w:tbl"):
        hang = [c for c in t.con if c.ten == "w:tr"]
        dau = next(t.duyet("w:p"), None)
        # khối chữ ký không được rơi một mình sang trang mới: giữ đoạn chữ ngay trên đi cùng
        i = t.cha.con.index(t)
        truoc = t.cha.con[i - 1] if i else None
        if dau is not None and truoc is not None and truoc.ten == "w:p" and so.get(id(truoc), -1) >= bat_dau and re.search(CHU_KY, "\n".join(d.doan[so[id(p)]].chu for p in t.duyet("w:p") if id(p) in so)):
            if not bat(d.doan[so[id(truoc)]].pp("keepNext")):
                s.them(truoc, "pPr", "keepNext", "<w:keepNext/>")
                dem["khối chữ ký: giữ cùng trang với đoạn trên"] += 1
        if len(hang) < 2 or dau is None or so.get(id(dau), 0) < bat_dau:
            continue
        for i, h in enumerate(hang):
            tr = h.tim("w:trPr")
            if not (tr and tr.tim("w:cantSplit")):
                s.them(h, "trPr", "cantSplit", "<w:cantSplit/>")
                dem["hàng bảng: không cắt ngang"] += 1
            if i == 0 and len(hang) > HANG_GIU and not (tr and tr.tim("w:tblHeader")):
                s.them(h, "trPr", "tblHeader", "<w:tblHeader/>")
                dem["bảng dài: lặp hàng đầu ở trang sau"] += 1
            if len(hang) <= HANG_GIU and i < len(hang) - 1:
                for p in h.duyet("w:p"):
                    if id(p) in so and not bat(d.doan[so[id(p)]].pp("keepNext")):
                        s.them(p, "pPr", "keepNext", "<w:keepNext/>")
                        dem["ô bảng: giữ bảng trọn một trang"] += 1


def den_trang(b, la_kieu, dem):
    """Đưa màu chữ, màu đường kẻ về đen và bỏ tô nền. Kiểu bảng để nguyên, vì bảng dùng Table Grid thì không đụng tới chúng."""
    def mot(k):
        if la_kieu and b'w:type="table"' in k[0][:200]:
            return k[0]
        t, n = re.subn(rb'<w:color\b(?![^<>]*w:val="(?:auto|000000)"[^<>]*/>)[^<>]*/>', b'<w:color w:val="000000"/>', k[0])
        t, m = re.subn(rb'(<w:(?!color\b|shd\b)\w+ [^<>]*?w:color=")(?!auto|000000)[^"]*"', rb'\1auto"', t)
        t = re.sub(rb'(<w:(?!color\b)\w+ [^<>]*?w:color="auto"[^<>]*?) w:theme(?:Color|Tint|Shade)="[^"]*"', rb"\1", t)
        t, o = re.subn(rb'<w:shd\b(?=[^<>]*w:fill="(?!auto|FFFFFF|ffffff))[^<>]*/>', b"", t)
        for nhan, so in (("màu chữ thành đen", n), ("màu đường kẻ thành đen", m), ("bỏ tô nền", o)):
            if so:
                dem[("kiểu: " if la_kieu else "") + nhan] += so
        return t
    return re.sub(rb"<w:style\b.*?</w:style>" if la_kieu else rb"(?s).+", mot, b, flags=re.S)


def trinh_bay(tep, pv, dem, q):
    """Luật trình bày trong evaluation/rules.json: {tên phần: nội dung mới}. Chạy sau khi cỡ chữ đã đúng mẫu."""
    d, thay = Docx(tep), {}
    co, bia, luoi = co_than(d), het_bia(d), ma_luoi(d)
    for n, doan in cac_phan(d):
        s = Sua(d.chu(n))
        P = list(cac_nut(s.goc, "w:p"))
        if "bullets" in pv:
            for x, p in zip(doan, P):
                if (moi := doi_dau_go_tay(x.chu)) == x.chu:
                    continue
                t = next((t for r in cac_run(p) for t in r.con if t.ten == "w:t" and s.b[t.than:t.cuoi].strip()), None)
                cu = html.unescape(s.b[t.than:t.cuoi].decode()) if t else ""
                i = len(cu) - len(cu.lstrip())
                j = len(moi) - len(moi.lstrip())
                if not cu[i:]:
                    continue
                them = " " if len(moi) > len(x.chu) else ""  # chấm tròn dính liền chữ thì thêm một khoảng trắng
                s.chu.append((t.dau, t.het, f'<w:t xml:space="preserve">{html.escape(cu[:i] + moi[j] + them + cu[i + 1:], quote=False)}</w:t>'.encode()))
                dem["chấm tròn gõ tay thành dấu gạch"] += 1
        if "italics" in pv:
            for x, p in zip(doan, P):
                for r, nr in zip(x.run, cac_run(p)):
                    if la_nghieng_nho(x, r, co):
                        for t in ("i", "iCs"):
                            s.them(nr, "rPr", t, bat_tat(t, False))
                        dem["chữ nghiêng nhỏ thành chữ đứng"] += 1
        if "table-grid" in pv and n == "word/document.xml":
            so = {x.p: x.so for x in doan}
            an = "khung_hien" in nap_luat(tep)[0]["loi"]
            for t, nt in zip(d.goc.iter(w("tbl")), s.goc.duyet("w:tbl")):
                if an and khung_hien(d, t):
                    s.them(nt, "tblPr", "tblBorders", KHONG_VIEN)
                    for o in nt.duyet("w:tc"):
                        s.them(o, "tcPr", "tcBorders", None)
                    dem["bảng xếp quốc hiệu, chữ ký: ẩn viền"] += 1
                    continue
                if la_bo_cuc(d, t, so.get(next(t.iter(w("p")), None), 0) < bia) or not bang_lech(d, t):
                    continue
                s.them(nt, "tblPr", "tblStyle", f'<w:tblStyle w:val="{luoi or "TableGrid"}"/>')
                for ten in ("tblBorders", "shd"):
                    s.them(nt, "tblPr", ten, None)
                for h in (c for c in nt.con if c.ten == "w:tr"):
                    s.them(h, "tblPrEx", "tblBorders", None)
                    for o in (c for c in h.con if c.ten == "w:tc"):
                        for ten in ("tcBorders", "shd"):
                            s.them(o, "tcPr", ten, None)
                dem["bảng về Table Grid"] += 1
        if "indent" in pv and n == "word/document.xml":
            for ma, x, trai, dau in lech_doan(d, q):
                pp = P[x.so].tim("w:pPr")
                cu = pp.tim("w:ind") if pp else None
                a = {k: v for k, v in (cu.a if cu else {}).items() if k in ("w:right", "w:end")}
                a.update({"w:left": str(trai), "w:hanging" if dau < 0 else "w:firstLine": str(abs(dau))})
                s.them(P[x.so], "pPr", "ind", "<w:ind " + " ".join(f'{k}="{v}"' for k, v in a.items()) + "/>")
                if ma == "hinh":
                    s.them(P[x.so], "pPr", "jc", '<w:jc w:val="center"/>')
                dem[TEN_LECH[ma]] += 1
            for x in dinh_bang(d):
                pp = P[x.so].tim("w:pPr")
                cu = pp.tim("w:spacing") if pp else None
                a = {**(cu.a if cu else {}), "w:before": "120"}
                s.them(P[x.so], "pPr", "spacing", "<w:spacing " + " ".join(f'{k}="{v}"' for k, v in a.items()) + "/>")
                dem["đoạn sau bảng: cách bảng 6 pt"] += 1
        if "cell-align" in pv and n == "word/document.xml":
            tat_ca = nap_luat(tep)[0]
            luat = tat_ca["o_bang"]
            so, o_nut = {x.p: x.so for x in doan}, dict(zip(d.goc.iter(w("tc")), s.goc.duyet("w:tc")))
            for t, nt in zip(d.goc.iter(w("tbl")), s.goc.duyet("w:tbl")):
                if so.get(next(t.iter(w("p")), None), 0) < bia or la_bo_cuc(d, t):
                    continue
                for _, x, can in lech_o(d, t, luat):
                    s.them(P[x.so], "pPr", "jc", f'<w:jc w:val="{can}"/>')
                    dem["ô bảng: căn theo loại dữ liệu"] += 1
                for o in o_can_giua(d, t, luat)[0] if "o_doc" in tat_ca["loi"] else []:
                    s.them(o_nut[o], "tcPr", "vAlign", '<w:vAlign w:val="center"/>')
                    dem["ô bảng: căn giữa theo chiều dọc"] += 1
                for dau, cuoi in lech_dem(d, t):
                    for x, phia in ((dau, ("before",)), (cuoi, ("after",))) if dau is not cuoi else ((dau, ("before", "after")),):
                        pp = P[x.so].tim("w:pPr")
                        cu = pp.tim("w:spacing") if pp else None
                        a = {k: v for k, v in (cu.a if cu else {}).items() if "Autospacing" not in k and "Lines" not in k}
                        a.update({f"w:{k}": "0" for k in phia})
                        s.them(P[x.so], "pPr", "spacing", "<w:spacing " + " ".join(f'{k}="{v}"' for k, v in a.items()) + "/>")
                    dem["ô bảng: khoảng trống trên và dưới bằng nhau"] += 1
                if (dem_doc := round(567 * luat["dem_doc"])) and t.find(f"{w('tblPr')}/{w('tblCellMar')}") is None:
                    s.them(nt, "tblPr", "tblCellMar", "<w:tblCellMar>" + "".join(
                        f'<w:{c} w:w="{v}" w:type="dxa"/>' for c, v in (("top", dem_doc), ("left", 108), ("bottom", dem_doc), ("right", 108))) + "</w:tblCellMar>")
                    dem["bảng: chừa khoảng trống giữa chữ và viền"] += 1
        thay[n] = s.ap() if s.dat or s.chu else d.chu(n)
    if (kieu := d.chu("word/styles.xml")) and dem["bảng về Table Grid"] and not luoi:
        thay["word/styles.xml"] = kieu.replace(b"</w:styles>", TABLE_GRID + b"</w:styles>")
    if "bullets" in pv and (so := d.chu("word/numbering.xml")):
        moi, k = gach(so.decode("utf-8"))
        if k:
            thay["word/numbering.xml"] = moi.encode("utf-8")
            dem["danh sách: chấm tròn thành - và +, tính theo cấp khai báo"] += k
    if "black-white" in pv:
        for n in [x for x in d.ten if re.fullmatch(PHAN_CHU + r"|word/(?:styles|numbering)\.xml", x)]:
            thay[n] = den_trang(thay.get(n) or d.chu(n), n == "word/styles.xml", dem)
    d.zip.close()
    return thay


def ghi(vao, ra, thay):
    with zipfile.ZipFile(vao) as z, zipfile.ZipFile(ra, "w", zipfile.ZIP_DEFLATED) as o:
        for m in z.infolist():
            if not m.is_dir():
                o.writestr(zipfile.ZipInfo(m.filename, m.date_time), thay.get(m.filename, z.read(m.filename)), compress_type=m.compress_type)


def chuan_hoa(vao, ra, q, pv=PHAM_VI):
    """Trả về (số chỗ sửa theo loại, các chỗ còn lệch mẫu). ra = None thì không giữ tệp kết quả."""
    pv, d, dem = set(pv), Docx(vao), Counter()
    tam = Path(str(ra or vao) + ".tam")
    try:
        nguon = vao
        if d.chu("word/styles.xml"):
            b, dem = sua_kieu(d, q, pv, d.chu("word/styles.xml"))
            if dem:
                ghi(vao, tam, {"word/styles.xml": b})
                nguon = tam
        d2 = Docx(nguon)
        b, them = sua_than(d2, q, pv, d2.chu("word/document.xml"))
        dem += them
        thay = {"word/document.xml": b, **({"word/styles.xml": d2.chu("word/styles.xml")} if nguon is tam else {})}
        d2.zip.close()
        ghi(vao, tam, thay)
        if pv & {"black-white", "table-grid", "italics", "cell-align", "indent", "bullets"}:
            thay.update(trinh_bay(tam, pv, dem, q))
            ghi(vao, tam, thay)
        kq = Docx(tam)
        dung = doi_dau_go_tay if "bullets" in pv else str
        if [x.chu for x in kq.doan] != [dung(x.chu) for x in d.doan]:
            raise LoiTep("chữ trong tệp bị thay đổi sau khi chỉnh, không ghi kết quả")
        con = quy_cach(kq, q)
        kq.zip.close()
        d.zip.close()
        if ra:
            tam.replace(ra)
    finally:
        tam.unlink(missing_ok=True)
    return dem, con


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tep", type=Path)
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--profile", required=True, help="tên mẫu trong profiles/ hoặc đường dẫn .json")
    p.add_argument("--scope", default=",".join(PHAM_VI), help="phần được phép sửa")
    p.add_argument("--dry-run", action="store_true", help="chỉ liệt kê chỗ sẽ sửa")
    p.add_argument("--overwrite", action="store_true", help="cho phép ghi đè tệp kết quả đã có")
    a = p.parse_args()
    pv = [x.strip() for x in a.scope.split(",") if x.strip()]
    la = [x for x in pv if x not in PHAM_VI and not re.fullmatch(r"headings-[1-9]", x)]
    if la or not pv:
        sys.exit(f"Lỗi: --scope không có {', '.join(la) or 'giá trị'}. Chọn trong: {', '.join(PHAM_VI)}, headings-1 đến headings-9")
    if not a.dry_run:
        if not a.output:
            sys.exit("Lỗi: cần -o để ghi tệp mới, hoặc --dry-run để xem trước")
        if a.output.resolve() == a.tep.resolve():
            sys.exit("Lỗi: tệp kết quả phải khác tệp gốc")
        if a.output.exists() and not a.overwrite:
            sys.exit(f"Lỗi: {a.output} đã có; thêm --overwrite nếu muốn thay")
    try:
        q = nap_mau(a.profile)
        dem, con = chuan_hoa(a.tep, None if a.dry_run else a.output, q, pv)
    except (LoiTep, OSError) as e:
        sys.exit(f"Lỗi: {e}")
    print("Sẽ sửa:" if a.dry_run else f"Đã ghi {a.output}:")
    for k, n in [x for x in dem.most_common() if x[1]] or [("không có gì cần sửa", 0)]:
        print(f"  {k}" + (f": {n} chỗ" if n else ""))
    if con:
        print("Còn khác mẫu (ngoài phạm vi đã chọn hoặc phải sửa tay):\n  " + "\n  ".join(con))
    if not a.dry_run:
        print("Tiếp theo: chạy render_pages.py rồi xem ảnh từng trang.")


if __name__ == "__main__":
    main()
