"""Đọc bảng thưởng và sinh các ca biên để thử công thức."""
import csv
import itertools

COT_CHU = "ABCDEFG"


def doc_bang(duong_dan="du_lieu/thuong_quy3_2026.csv"):
    """Mỗi dòng thành dict theo chữ cột: {"A": "NV001", "D": 412300000, ...}."""
    ra = []
    with open(duong_dan, encoding="utf-8") as f:
        r = csv.reader(f)
        next(r)
        for hang in r:
            d = {}
            for chu, gt in zip(COT_CHU, hang):
                if gt == "":
                    d[chu] = None
                elif chu in "DEFG":
                    d[chu] = int(gt)
                else:
                    d[chu] = gt
            ra.append(d)
    return ra


def tao_ca_bien(chi_tieu=500_000_000, buoc=100_000):
    """Doanh số nằm ngay dưới và đúng bằng từng ngưỡng 80%, 100%, 120%,
    ghép với nghỉ 0/1 ngày và thâm niên 2/3/4 năm, thêm 1 dòng mã trống."""
    nguong = [chi_tieu * 8 // 10, chi_tieu, chi_tieu * 12 // 10]
    doanh_so = [x for n in nguong for x in (n - buoc, n)]
    ra = []
    for k, (ds, nghi, tn) in enumerate(
            itertools.product(doanh_so, [0, 1], [2, 3, 4]), 1):
        ra.append({"A": f"BIEN{k:02d}", "B": "ca biên", "C": "",
                   "D": ds, "E": chi_tieu, "F": nghi, "G": tn})
    ra.append({"A": None, "B": "ca biên: mã trống", "C": None,
               "D": None, "E": None, "F": None, "G": None})
    return ra


def tien(x):
    """1234500 -> '1.234.500' (kiểu Việt Nam)."""
    if x in ("", None):
        return "(trống)"
    return f"{x:,.0f}".replace(",", ".")
