"""Đọc một ô ngày trong file Excel nhân sự, dù ô đó đang lưu kiểu gì."""
import unicodedata
from datetime import date, datetime, timedelta

import pandas as pd

from quy_dinh import DINH_DANG_NGAY

GOC_EXCEL = date(1899, 12, 30)   # ngày số 0 của Excel (hệ ngày 1900)


def trong(o):                    # ô trống: None, NaN, NaT hoặc chuỗi rỗng
    if isinstance(o, str):
        return not o.strip()
    return o is None or pd.isna(o)


def kieu_o(o):                   # dùng để đếm các kiểu ô trong file
    if trong(o):
        return "trống"
    if isinstance(o, (datetime, date)):
        return "ngày thật"
    if isinstance(o, (int, float)):
        return "số"
    return "chữ"


def doc_ngay(o):
    """Trả về date, hoặc None nếu ô trống hay không đọc chắc chắn được."""
    if trong(o):
        return None
    if isinstance(o, datetime):          # ô ngày thật (kể cả Timestamp)
        return o.date()
    if isinstance(o, date):
        return o
    if isinstance(o, (int, float)):      # ô bị đổi sang General: số seri
        if float(o).is_integer() and 20000 <= o <= 80000:
            return GOC_EXCEL + timedelta(days=int(o))
        return None
    try:                                 # ô chữ: chỉ nhận đúng một định dạng
        return datetime.strptime(o.strip(), DINH_DANG_NGAY).date()
    except ValueError:
        return None


def khong_dau(chu):              # "Không XĐTH" -> "khong xdth"
    chu = str(chu).replace("đ", "d").replace("Đ", "D")
    tach = unicodedata.normalize("NFD", chu)
    bo_dau = "".join(c for c in tach if unicodedata.category(c) != "Mn")
    return " ".join(bo_dau.lower().split())
