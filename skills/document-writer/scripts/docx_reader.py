"""Đọc .docx bằng thư viện chuẩn: đoạn văn, định dạng thực tế, danh sách. Các script khác dùng chung."""
import re
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
TOI_DA = 200 * 1024 * 1024  # một phần XML lớn hơn mức này thì từ chối đọc


class LoiTep(Exception):
    pass


def w(ten):
    return W + ten


def gia_tri(nut, ten="val", mac_dinh=None):
    return mac_dinh if nut is None else nut.get(w(ten), mac_dinh)


def bat(nut):
    """Thuộc tính bật/tắt của Word: có thẻ là bật, trừ khi w:val là 0/false/off."""
    return None if nut is None else gia_tri(nut, mac_dinh="1") not in ("0", "false", "off", "none")


class Docx:
    def __init__(self, duong_dan):
        try:
            self.zip = zipfile.ZipFile(duong_dan)
        except (zipfile.BadZipFile, OSError) as e:
            raise LoiTep(f"Không mở được {duong_dan}: {e}. Tệp .doc cũ phải lưu lại thành .docx.") from e
        self.ten = set(self.zip.namelist())
        if "word/document.xml" not in self.ten:
            raise LoiTep(f"{duong_dan} không phải tệp Word .docx")
        self.goc = self.xml("word/document.xml")
        self.than = self.goc.find(w("body"))
        self._kieu = {}
        self._mac_dinh = (None, None)
        self._kieu_mac_dinh = None
        self._chu_de = None
        self._doc_kieu()
        self._doc_danh_sach()
        self.doan = [Doan(self, i, p) for i, p in enumerate(self._cac_p(self.than))]

    def chu(self, ten):
        if ten not in self.ten:
            return None
        if self.zip.getinfo(ten).file_size > TOI_DA:
            raise LoiTep(f"{ten} quá lớn, không đọc")
        return self.zip.read(ten)

    def xml(self, ten):
        b = self.chu(ten)
        if b is None:
            return None
        if b"<!DOCTYPE" in b[:4096] or b"<!ENTITY" in b:
            raise LoiTep(f"{ten} có khai báo DTD, không đọc vì lý do an toàn")
        try:
            return ET.fromstring(b)
        except ET.ParseError as e:
            raise LoiTep(f"{ten} hỏng: {e}") from e

    def _cac_p(self, nut, trong_bang=False):
        """Duyệt mọi đoạn theo thứ tự, bỏ bản dự phòng của mc:AlternateContent để không đếm hai lần."""
        for con in nut:
            if con.tag == MC + "Fallback":
                continue
            bang = trong_bang or con.tag == w("tbl")
            if con.tag == w("p"):
                yield con, bang
            yield from self._cac_p(con, bang)

    def _doc_kieu(self):
        s = self.xml("word/styles.xml")
        if s is None:
            return
        md = s.find(w("docDefaults"))
        if md is not None:
            self._mac_dinh = (md.find(f"{w('pPrDefault')}/{w('pPr')}"), md.find(f"{w('rPrDefault')}/{w('rPr')}"))
        for k in s.iter(w("style")):
            ma = k.get(w("styleId"))
            self._kieu[ma] = dict(ten=gia_tri(k.find(w("name")), mac_dinh=ma), cha=gia_tri(k.find(w("basedOn"))),
                                  pPr=k.find(w("pPr")), rPr=k.find(w("rPr")))
            if k.get(w("type")) == "paragraph" and k.get(w("default")) in ("1", "true"):
                self._kieu_mac_dinh = ma

    def phong_chu_de(self, loai):
        """Tên phông thật của 'major' (đề mục) hoặc 'minor' (thân bài) trong chủ đề của tệp."""
        if self._chu_de is None:
            t = self.xml("word/theme/theme1.xml")
            self._chu_de = {k: n.get("typeface") or None for k in ("major", "minor") if t is not None
                            and (n := t.find(f".//{A}{k}Font/{A}latin")) is not None}
        return self._chu_de.get(loai)

    def chuoi_kieu(self, ma):
        da_qua = []
        ma = ma or self._kieu_mac_dinh
        while ma in self._kieu and ma not in da_qua:
            da_qua.append(ma)
            ma = self._kieu[ma]["cha"]
        return [self._kieu[m] for m in da_qua]

    def _doc_danh_sach(self):
        self.cap_ds, self.thut_ds = {}, {}
        n = self.xml("word/numbering.xml")
        if n is None:
            return
        khung, lui = {}, {}
        for a in n.iter(w("abstractNum")):
            khung[a.get(w("abstractNumId"))] = {
                c.get(w("ilvl")): (gia_tri(c.find(w("numFmt")), mac_dinh="decimal"),
                                   gia_tri(c.find(w("lvlText")), mac_dinh=""),
                                   int(gia_tri(c.find(w("start")), mac_dinh="1")))
                for c in a.findall(w("lvl"))}
            lui[a.get(w("abstractNumId"))] = {c.get(w("ilvl")): c.find(f"{w('pPr')}/{w('ind')}") for c in a.findall(w("lvl"))}
        for m in n.iter(w("num")):
            for cap, v in lui.get(gia_tri(m.find(w("abstractNumId"))), {}).items():
                self.thut_ds[(m.get(w("numId")), cap)] = v
            for cap, v in khung.get(gia_tri(m.find(w("abstractNumId"))), {}).items():
                self.cap_ds[(m.get(w("numId")), cap)] = v


class Doan:
    def __init__(self, doc, so, cap):
        self.doc, self.so = doc, so
        self.p, self.trong_bang = cap
        self.pPr = self.p.find(w("pPr"))
        self.kieu = gia_tri(self.pPr.find(w("pStyle"))) if self.pPr is not None else None
        self.chuoi = doc.chuoi_kieu(self.kieu)
        self.run = list(self._cac_run(self.p))
        self.chu = "".join(self._chu_run(r) for r in self.run)

    def _cac_run(self, nut):
        for con in nut:
            if con.tag in (w("p"), w("del"), w("moveFrom"), MC + "Fallback"):
                continue
            if con.tag == w("r"):
                yield con
            else:
                yield from self._cac_run(con)

    @staticmethod
    def _chu_run(r):
        ra = []
        for c in r:
            if c.tag == w("t"):
                ra.append(c.text or "")
            elif c.tag == w("tab"):
                ra.append("\t")
            elif c.tag in (w("br"), w("cr")):
                ra.append("\n")
            elif c.tag == w("noBreakHyphen"):
                ra.append("-")
        return "".join(ra)

    def chu_cua(self, r):
        return self._chu_run(r)

    def pp(self, ten):
        """Thuộc tính đoạn đang có hiệu lực: trực tiếp, rồi kiểu, rồi mặc định."""
        for g in [self.pPr, *(k["pPr"] for k in self.chuoi), self.doc._mac_dinh[0]]:
            if g is not None and g.find(w(ten)) is not None:
                return g.find(w(ten))
        return None

    def _nguon_rpr(self, r):
        """Các nơi đặt định dạng chữ, gần nhất trước: ngay trên run, kiểu chữ của run (mã lệnh, Strong), kiểu đoạn, mặc định."""
        rieng = r.find(w("rPr")) if r is not None else None
        ma = gia_tri(rieng.find(w("rStyle"))) if rieng is not None else None
        return [rieng, *(k["rPr"] for k in (self.doc.chuoi_kieu(ma) if ma in self.doc._kieu else ())), *(k["rPr"] for k in self.chuoi), self.doc._mac_dinh[1]]

    def rp(self, r, ten):
        for g in self._nguon_rpr(r):
            if g is not None and g.find(w(ten)) is not None:
                return g.find(w(ten))
        return None

    def phong(self, r):
        for g in self._nguon_rpr(r):
            f = g.find(w("rFonts")) if g is not None else None
            if f is None:
                continue
            # cùng một chỗ có cả hai thì Word dùng phông theo chủ đề
            if t := f.get(w("asciiTheme")):
                return self.doc.phong_chu_de("major" if t.startswith("major") else "minor")
            if f.get(w("ascii")):
                return f.get(w("ascii"))
        return None

    def co_chu(self, r):
        v = gia_tri(self.rp(r, "sz"))
        return float(v) / 2 if v else None

    def gian_dong(self):
        """Giãn dòng theo số lần; None nếu đặt theo pt."""
        # Word gộp từng thuộc tính: đoạn chỉ đặt "before" thì "line" vẫn lấy từ kiểu
        cac = [g.find(w("spacing")) for g in [self.pPr, *(k["pPr"] for k in self.chuoi), self.doc._mac_dinh[0]] if g is not None]
        s = next((n for n in cac if n is not None and n.get(w("line"))), None)
        if s is None:
            return 1.0
        return round(int(s.get(w("line"))) / 240, 2) if s.get(w("lineRule"), "auto") == "auto" else None

    def thut(self):
        """(lùi trái, lùi dòng đầu) tính bằng twip, 567 twip là 1 cm. Dòng đầu âm nghĩa là lùi treo."""
        n, rieng = self.pp("numPr"), [] if self.pPr is None else [self.pPr.find(w("ind"))]
        ds = [] if n is None else [self.doc.thut_ds.get((gia_tri(n.find(w("numId"))), gia_tri(n.find(w("ilvl")), mac_dinh="0")))]
        # lề của danh sách đứng ngay sau nơi khai báo danh sách, trước các kiểu cha: List Bullet không lấy thụt đầu dòng của Normal
        noi = 0 if self.pPr is not None and self.pPr.find(w("numPr")) is not None else \
            next((i + 1 for i, k in enumerate(self.chuoi) if k["pPr"] is not None and k["pPr"].find(w("numPr")) is not None), 0)
        kieu = [k["pPr"].find(w("ind")) if k["pPr"] is not None else None for k in self.chuoi]
        trai = dau = None
        for i in [*rieng, *kieu[:noi], *ds, *kieu[noi:]]:
            if i is None:
                continue
            if trai is None:
                trai = i.get(w("left"), i.get(w("start")))
            if dau is None:
                dau = "-" + i.get(w("hanging")) if i.get(w("hanging")) else i.get(w("firstLine"))
        return int(float(trai or 0)), int(float(dau or 0))

    def cap_de_muc(self):
        for k in self.chuoi:
            m = re.fullmatch(r"(?:heading|tiêu đề|đầu đề)\s*(\d)", (k["ten"] or "").strip().lower())
            if m:
                return int(m[1])
        o = self.pp("outlineLvl")
        cap = int(gia_tri(o, mac_dinh="9")) if o is not None else 9
        return cap + 1 if cap < 9 else 0

    def danh_sach(self):
        """(numId, cấp, kiểu số, mẫu chữ, số bắt đầu) hoặc None."""
        n = self.pp("numPr")
        if n is None:
            return None
        ma, cap = gia_tri(n.find(w("numId"))), gia_tri(n.find(w("ilvl")), mac_dinh="0")
        if not ma or ma == "0" or (ma, cap) not in self.doc.cap_ds:
            return None
        return (ma, int(cap), *self.doc.cap_ds[(ma, cap)])
