"""Bộ đọc và tính thử một phần nhỏ công thức Excel, chỉ dùng Python thuần.

Hỗ trợ: số, phần trăm, chuỗi, TRUE/FALSE, ô (A2...), + - * / ^ &,
so sánh = <> < <= > >=, các hàm IF, IFS, AND, OR, NOT, ROUND, LET.
Không phải bản sao của Excel: chỉ dùng để thử nhanh trên dữ liệu mẫu.
"""
import re
from decimal import ROUND_HALF_UP, Decimal


class LoiCongThuc(Exception):
    pass


TOKEN = re.compile(r"""
  (?P<so>\d+(\.\d+)?)
 |(?P<chuoi>"(?:[^"]|"")*")
 |(?P<o>\$?[A-Z]{1,3}\$?\d+)
 |(?P<ten>[A-Za-z_][A-Za-z0-9_.]*)
 |(?P<ss><>|<=|>=|=|<|>)
 |(?P<toan>[-+*/^&%])
 |(?P<ngoac>[(),])
 |(?P<trang>\s+)
""", re.VERBOSE)


def tach_token(ct):
    ct = ct.strip()
    if ct.startswith("="):
        ct = ct[1:]
    ra, i = [], 0
    while i < len(ct):
        m = TOKEN.match(ct, i)
        if not m:
            kt = ct[i]
            goi_y = ""
            if kt in "“”‘’":
                goi_y = " (dấu nháy cong: hãy gõ lại bằng dấu nháy thẳng \")"
            raise LoiCongThuc(f"Ký tự lạ {kt!r} ở vị trí {i + 1}{goi_y}")
        loai = m.lastgroup
        if loai != "trang":
            ra.append((loai, m.group()))
        i = m.end()
    return ra


class BoDoc:
    """Đọc token thành cây, theo thứ tự ưu tiên phép toán của Excel."""

    def __init__(self, ct):
        self.t, self.i = tach_token(ct), 0

    def xem(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def lay(self, gt=None):
        loai, v = self.xem()
        if gt is not None and v != gt:
            raise LoiCongThuc(f"Cần {gt!r} nhưng gặp {v!r}")
        self.i += 1
        return loai, v

    def doc(self):
        cay = self.so_sanh()
        if self.i != len(self.t):
            raise LoiCongThuc(f"Thừa {self.xem()[1]!r} sau công thức")
        return cay

    def so_sanh(self):
        trai = self.noi_chuoi()
        while self.xem()[0] == "ss":
            op = self.lay()[1]
            trai = ("phep", op, trai, self.noi_chuoi())
        return trai

    def noi_chuoi(self):
        trai = self.cong()
        while self.xem()[1] == "&":
            self.lay()
            trai = ("phep", "&", trai, self.cong())
        return trai

    def cong(self):
        trai = self.nhan()
        while self.xem()[1] in ("+", "-"):
            op = self.lay()[1]
            trai = ("phep", op, trai, self.nhan())
        return trai

    def nhan(self):
        trai = self.mu()
        while self.xem()[1] in ("*", "/"):
            op = self.lay()[1]
            trai = ("phep", op, trai, self.mu())
        return trai

    def mu(self):
        trai = self.mot_ngoi()
        while self.xem()[1] == "^":
            self.lay()
            trai = ("phep", "^", trai, self.mot_ngoi())
        return trai

    def mot_ngoi(self):
        if self.xem()[1] in ("-", "+"):
            op = self.lay()[1]
            x = self.mot_ngoi()
            return ("am", x) if op == "-" else x
        x = self.co_ban()
        while self.xem()[1] == "%":
            self.lay()
            x = ("pt", x)
        return x

    def co_ban(self):
        loai, v = self.lay()
        if loai == "so":
            return ("so", float(v), v)
        if loai == "chuoi":
            return ("chuoi", v[1:-1].replace('""', '"'))
        if loai == "o":
            return ("o", v.replace("$", ""))
        if v == "(":
            x = self.so_sanh()
            self.lay(")")
            return x
        if loai == "ten":
            if self.xem()[1] == "(":
                self.lay("(")
                ds = []
                if self.xem()[1] != ")":
                    ds.append(self.so_sanh())
                    while self.xem()[1] == ",":
                        self.lay()
                        ds.append(self.so_sanh())
                self.lay(")")
                return ("ham", v.upper(), ds)
            if v.upper() in ("TRUE", "FALSE"):
                return ("dung_sai", v.upper() == "TRUE")
            return ("ten", v.lower())
        raise LoiCongThuc(f"Không hiểu {v!r}")


def lam_tron(x, so_chu_so):
    """ROUND của Excel: .5 làm tròn ra xa số 0 (khác round() của Python)."""
    buoc = Decimal(1).scaleb(-int(so_chu_so))
    q = (Decimal(repr(x)) / buoc).quantize(Decimal(1), ROUND_HALF_UP)
    return float(q * buoc)


def so(v):
    if v is None:
        return 0.0
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(v)
    except ValueError:
        raise LoiCongThuc("#VALUE!: không đổi được chữ thành số")


def so_sanh(op, a, b):
    if a is None:
        a = "" if isinstance(b, str) else 0.0
    if b is None:
        b = "" if isinstance(a, str) else 0.0
    if isinstance(a, str) and isinstance(b, str):
        a, b = a.lower(), b.lower()
    elif isinstance(a, str) or isinstance(b, str):
        # Excel: mọi số đều "nhỏ hơn" mọi chuỗi
        a, b = (1, 0) if isinstance(a, str) else (0, 1)
    else:
        a, b = so(a), so(b)
    return {"=": a == b, "<>": a != b, "<": a < b,
            "<=": a <= b, ">": a > b, ">=": a >= b}[op]


class BoTinh:
    """Tính cây công thức cho một dòng. vet ghi lại nhánh IF/IFS đã đi."""

    def __init__(self, dong):
        self.dong, self.vet = dong, []

    def tinh(self, n, bien=None):
        bien = bien or {}
        k = n[0]
        if k == "so":
            return n[1]
        if k in ("chuoi", "dung_sai"):
            return n[1]
        if k == "o":
            return self.dong.get(re.sub(r"\d", "", n[1]))
        if k == "ten":
            if n[1] not in bien:
                raise LoiCongThuc(f"#NAME?: không biết tên {n[1]!r}")
            return bien[n[1]]
        if k == "am":
            return -so(self.tinh(n[1], bien))
        if k == "pt":
            return so(self.tinh(n[1], bien)) / 100
        if k == "phep":
            a, b = self.tinh(n[2], bien), self.tinh(n[3], bien)
            op = n[1]
            if op in ("=", "<>", "<", "<=", ">", ">="):
                return so_sanh(op, a, b)
            if op == "&":
                return f"{'' if a is None else a}{'' if b is None else b}"
            a, b = so(a), so(b)
            if op == "/" and b == 0:
                raise LoiCongThuc("#DIV/0!")
            return {"+": a + b, "-": a - b, "*": a * b,
                    "/": a / b if b else 0, "^": a ** b}[op]
        return self.ham(n[1], n[2], bien)

    def ham(self, ten, ds, bien):
        t = lambda x: self.tinh(x, bien)  # noqa: E731
        if ten == "IF":
            dk = bool(so(t(ds[0])))
            self.vet.append(dk)
            if dk:
                return t(ds[1])
            return t(ds[2]) if len(ds) > 2 else False
        if ten == "IFS":
            for j in range(0, len(ds), 2):
                if bool(so(t(ds[j]))):
                    self.vet.append(j // 2)
                    return t(ds[j + 1])
            raise LoiCongThuc("#N/A: IFS không có điều kiện nào đúng")
        if ten == "AND":
            return all(bool(so(t(x))) for x in ds)
        if ten == "OR":
            return any(bool(so(t(x))) for x in ds)
        if ten == "NOT":
            return not bool(so(t(ds[0])))
        if ten == "ROUND":
            return lam_tron(so(t(ds[0])), so(t(ds[1])))
        if ten == "LET":
            moi = dict(bien)
            for j in range(0, len(ds) - 1, 2):
                moi[ds[j][1]] = self.tinh(ds[j + 1], moi)
            return self.tinh(ds[-1], moi)
        raise LoiCongThuc(f"Chưa hỗ trợ hàm {ten}")


def doc(ct):
    return BoDoc(ct).doc()


def tinh(cay, dong):
    bt = BoTinh(dong)
    return bt.tinh(cay), tuple(bt.vet)


def muc_uu_tien(op):
    if op == "&":
        return 2
    if op in "+-":
        return 3
    if op in "*/":
        return 4
    return 5 if op == "^" else 1


def viet(n):
    """In lại một nhánh của cây thành công thức gọn trên một dòng."""
    k = n[0]
    if k == "so":
        return n[2]
    if k == "chuoi":
        return '"' + n[1].replace('"', '""') + '"'
    if k == "dung_sai":
        return "TRUE" if n[1] else "FALSE"
    if k in ("o", "ten"):
        return n[1]
    if k == "am":
        return "-" + viet(n[1])
    if k == "pt":
        return viet(n[1]) + "%"
    if k == "phep":
        uu = muc_uu_tien(n[1])
        trai, phai = viet(n[2]), viet(n[3])
        if n[2][0] == "phep" and muc_uu_tien(n[2][1]) < uu:
            trai = f"({trai})"
        if n[3][0] == "phep" and muc_uu_tien(n[3][1]) <= uu:
            phai = f"({phai})"
        return trai + n[1] + phai
    return n[1] + "(" + ", ".join(viet(x) for x in n[2]) + ")"
