"""Các hàm làm sạch dùng chung cho gop_bao_cao.py."""
import re
import unicodedata
from datetime import datetime

import pandas as pd

# Mọi cách đặt tên cột từng gặp (đã bỏ dấu, viết thường) -> tên chuẩn
TEN_COT = {
    "ngay": "ngay", "ngay ban": "ngay",
    "ma don": "ma_don", "ma dh": "ma_don", "so don hang": "ma_don",
    "chi nhanh": "chi_nhanh", "cn": "chi_nhanh",
    "san pham": "san_pham", "ten hang": "san_pham", "mat hang": "san_pham",
    "so luong": "so_luong", "sl": "so_luong",
    "doanh thu": "doanh_thu", "thanh tien": "doanh_thu",
}
COT_BAT_BUOC = ["ngay", "ma_don", "chi_nhanh", "san_pham", "so_luong",
                "doanh_thu"]

# Mọi cách gõ tên chi nhánh (đã bỏ dấu, viết thường) -> một tên thống nhất
CHI_NHANH = {
    "ha noi": "Hà Nội", "hn": "Hà Nội",
    "hcm": "TP.HCM", "tp hcm": "TP.HCM", "tp ho chi minh": "TP.HCM",
    "sai gon": "TP.HCM",
    "da nang": "Đà Nẵng", "dn": "Đà Nẵng",
    "can tho": "Cần Thơ", "ct": "Cần Thơ",
}


def khoa(chu):
    """Đưa chữ về dạng gọn để so sánh: bỏ dấu, viết thường, bỏ ký hiệu.

    'Doanh Thu (VNĐ)' -> 'doanh thu'     'TP. Hồ Chí Minh' -> 'tp ho chi minh'
    """
    chu = str(chu).replace("đ", "d").replace("Đ", "D")
    chu = unicodedata.normalize("NFD", chu)      # tách chữ cái và dấu
    chu = "".join(k for k in chu if unicodedata.category(k) != "Mn")
    chu = re.sub(r"\(.*?\)", " ", chu.lower())   # bỏ phần trong ngoặc
    return re.sub(r"[^a-z0-9]+", " ", chu).strip()


def tim_dong_tieu_de(bang, so_dong_xet=10):
    """Tìm dòng chứa tên cột: dòng đầu tiên có ít nhất 3 tên cột quen thuộc."""
    for i in range(min(so_dong_xet, len(bang))):
        so_ten_quen = sum(khoa(o) in TEN_COT for o in bang.iloc[i])
        if so_ten_quen >= 3:
            return i
    return None                                  # không tìm thấy


def doc_so(o):
    """'1.250.000', '1,250,000', '1.250.000 đ' hay số thật -> số nguyên."""
    if pd.isna(o):
        return None                              # ô trống
    if isinstance(o, (int, float)):
        return round(o)                          # ô đã là số: giữ nguyên
    chi_so = re.sub(r"\D", "", str(o))           # ô chữ: chỉ giữ chữ số
    return int(chi_so) if chi_so else None


def doc_ngay(o):
    """Ngày thật của Excel giữ nguyên; chữ '05/01/2026' đọc NGÀY/THÁNG/NĂM."""
    if isinstance(o, datetime):
        return o
    try:
        return datetime.strptime(str(o).strip(), "%d/%m/%Y")
    except ValueError:
        return None                              # không phải ngày


def doc_chi_nhanh(o):
    """'Sài Gòn', 'HCM', 'tp hcm'... -> 'TP.HCM'. Tên lạ -> ô trống."""
    return CHI_NHANH.get(khoa(o))


def so_vn(so):
    """1250000 -> '1.250.000' (dấu chấm ngăn hàng nghìn kiểu Việt Nam)."""
    return f"{so:,.0f}".replace(",", ".")
