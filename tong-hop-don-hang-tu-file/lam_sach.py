"""Các hàm làm sạch cho file xuất đơn hàng của sàn."""
import re
import unicodedata
from datetime import datetime

import pandas as pd

TEN_COT = {  # khóa (bỏ dấu, viết thường) -> tên chuẩn
    "ma don hang": "ma_don", "ngay dat hang": "thoi_gian",
    "thoi gian dat": "thoi_gian", "trang thai": "trang_thai",
    "sku": "sku", "so luong": "sl", "gia ban": "gia_ban",
    "ma giam gia cua shop": "voucher", "phi van chuyen shop chiu": "ship_shop",
    "tong thanh toan": "tong_tt", "tong gia tri don hang": "tong_tt",
}
CAN_CO = ["ma_don", "thoi_gian", "trang_thai", "sku", "sl", "gia_ban",
          "voucher", "ship_shop", "tong_tt"]
TRANG_THAI = {
    "hoan thanh": "hoan_thanh", "da hoan thanh": "hoan_thanh",
    "da huy": "huy", "tra hang hoan tien": "tra_hang",
    "dang giao": "dang_giao", "dang van chuyen": "dang_giao",
}
CACH_VIET_NGAY = ("%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M")


def khoa(chu):
    """'Phí vận chuyển (Shop chịu)' -> 'phi van chuyen shop chiu'."""
    chu = str(chu).replace("đ", "d").replace("Đ", "D")
    chu = unicodedata.normalize("NFD", chu)
    chu = "".join(c for c in chu if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", chu).split())


def so_vn(so):
    """1250000 -> '1.250.000' (dấu chấm hàng nghìn kiểu Việt Nam)."""
    return f"{int(so):,}".replace(",", ".")


def phan_tram(so, so_chu_so=1):
    """0.1234 -> '12,3%'."""
    return f"{so * 100:.{so_chu_so}f}".replace(".", ",") + "%"


def doc_tien(o):
    """Ô tiền -> số nguyên đồng. Ô số giữ nguyên, ô chữ chỉ lấy chữ số."""
    if o is None or (not isinstance(o, str) and pd.isna(o)):
        return None
    if isinstance(o, (int, float)):
        return int(round(o))
    so = re.sub(r"\D", "", o)          # '₫129.000' -> '129000'
    return int(so) if so else None


def doc_thoi_gian(o):
    """Ô thời gian -> datetime. Ô chữ đọc theo đúng định dạng đã biết."""
    if isinstance(o, datetime):
        return o
    if isinstance(o, str):
        for dang in CACH_VIET_NGAY:
            try:
                return datetime.strptime(o.strip(), dang)
            except ValueError:
                pass
    return None                         # không đọc được: trả rỗng, không đoán


def doc_trang_thai(o):
    return TRANG_THAI.get(khoa(o))


def chuan_sku(o):
    return None if o is None or pd.isna(o) else str(o).strip().upper()
