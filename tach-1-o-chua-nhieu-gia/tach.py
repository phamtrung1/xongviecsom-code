"""Các hàm tách MỘT ô chứa nhiều giá trị thành một danh sách."""
import re

import pandas as pd

# Dấu phân cách được chấp nhận: phẩy, chấm phẩy, xuống dòng (Alt+Enter).
# Nếu file của bạn dùng thêm dấu khác (ví dụ "|"), thêm vào trong ngoặc.
DAU_TACH = re.compile(r"[,;\r\n]+")


def so_vn(n):
    """1234567 -> '1.234.567' (dấu chấm phân cách hàng nghìn)."""
    return f"{n:,.0f}".replace(",", ".")


def tach_o(o):
    """'A, B;\\nC, ' -> ['A', 'B', 'C']: bỏ khoảng trắng thừa, bỏ phần rỗng."""
    if pd.isna(o):
        return []
    if isinstance(o, float) and o.is_integer():
        o = int(o)                      # ô số 12.0 -> '12', không phải '12.0'
    cac_phan = DAU_TACH.split(str(o))
    return [p.strip() for p in cac_phan if p.strip()]


def tach_ma(o):
    """Tách ô mã hàng; viết hoa và bỏ dấu cách lọt vào giữa mã."""
    return [p.upper().replace(" ", "") for p in tach_o(o)]


def tach_so_luong(o):
    """Tách ô số lượng thành số nguyên. Có phần không phải số -> None."""
    cac_phan = tach_o(o)
    if not all(p.isdigit() for p in cac_phan):
        return None
    return [int(p) for p in cac_phan]


def hien(o):
    """In một ô cho dễ nhìn: xuống dòng trong ô hiện thành ký hiệu ↵."""
    if pd.isna(o):
        return "(trống)"
    if isinstance(o, str):
        return '"' + o.replace("\n", "↵") + '"'
    return str(o)
