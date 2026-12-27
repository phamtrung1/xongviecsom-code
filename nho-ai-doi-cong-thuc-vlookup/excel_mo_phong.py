"""Tái hiện cách Excel tính VLOOKUP (khớp chính xác), COUNTIF và SUMIF,
theo mô tả trên trang hỗ trợ chính thức của Microsoft.

Chỉ dùng để tạo "giá trị Excel đã tính" cho dữ liệu GIẢ LẬP, vì demo không
chạy Excel. Với file thật, hãy dùng giá trị mà chính Excel đã tính và lưu.
"""
import operator
import re

PHEP = {">=": operator.ge, "<=": operator.le, "<>": operator.ne,
        ">": operator.gt, "<": operator.lt, "=": operator.eq}


def vlookup_chinh_xac(gia_tri, bang, cot):
    """VLOOKUP(..., FALSE): lấy dòng ĐẦU TIÊN khớp, không phân biệt hoa thường."""
    for dong in bang:
        if str(dong[0]).upper() == str(gia_tri).upper():
            return dong[cot - 1]
    return None                                  # Excel báo lỗi #N/A


def khop_dieu_kien(o, dieu_kien):
    """Điều kiện kiểu ">=5000000" so số; điều kiện chữ so không phân biệt hoa thường."""
    m = re.fullmatch(r"(>=|<=|<>|>|<|=)(-?\d+(?:\.\d+)?)", str(dieu_kien))
    if m:
        return isinstance(o, (int, float)) and PHEP[m[1]](o, float(m[2]))
    return str(o).upper() == str(dieu_kien).upper()


def countif(vung, dieu_kien):
    return sum(khop_dieu_kien(o, dieu_kien) for o in vung)


def sumif(vung, dieu_kien, vung_cong):
    return sum(v for o, v in zip(vung, vung_cong)
               if khop_dieu_kien(o, dieu_kien) and isinstance(v, (int, float)))
