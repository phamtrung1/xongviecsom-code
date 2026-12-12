"""Quy tắc nhận diện sheet tháng, tên cột, ngày và số tiền (dùng chung)."""
import re
import unicodedata
from datetime import datetime

import pandas as pd

NAM = 2026  # năm của sổ chi phí

# Mọi cách đặt tên cột từng gặp (đã bỏ dấu, viết thường) -> tên chuẩn
TEN_COT = {
    "ngay": "ngay", "ngay ct": "ngay", "ngay chung tu": "ngay",
    "so phieu": "so_phieu", "so ct": "so_phieu", "so chung tu": "so_phieu",
    "noi dung": "noi_dung", "dien giai": "noi_dung",
    "bo phan": "bo_phan", "phong ban": "bo_phan",
    "so tien": "so_tien", "thanh tien": "so_tien",
}
COT_CHUAN = ["ngay", "so_phieu", "noi_dung", "bo_phan", "so_tien"]
TEN_HIEN = {"thang": "Tháng", "ngay": "Ngày", "so_phieu": "Số phiếu",
            "noi_dung": "Nội dung", "bo_phan": "Bộ phận", "so_tien": "Số tiền",
            "kiem_tra": "Kiểm tra", "sheet_goc": "Sheet gốc",
            "dong_goc": "Dòng gốc"}

# Tên sheet tháng: T01, Tháng 2, T3-2026, thang 04, T6 ... và bản sao "(2)"
MAU_SHEET = re.compile(
    r"(?:t|thang)\s*0?(\d{1,2})(?:\s*[-/.]\s*(\d{4}))?(?:\s*\(\d+\))?")


def bo_dau(chu):
    """'Tháng 2' -> 'thang 2': đổi đ thành d, bỏ dấu, viết thường."""
    chu = chu.replace("đ", "d").replace("Đ", "D")
    chu = unicodedata.normalize("NFD", chu)
    chu = "".join(c for c in chu if unicodedata.category(c) != "Mn")
    return " ".join(chu.lower().split())


def khoa(chu):
    """'Số tiền (đ)' -> 'so tien': bỏ dấu, bỏ phần trong ngoặc, bỏ ký hiệu."""
    if not isinstance(chu, str):
        return ""
    chu = re.sub(r"\(.*?\)", " ", bo_dau(chu))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", chu).split())


def thang_tu_ten_sheet(ten):
    """Trả về số tháng (1-12) nếu tên sheet là sheet tháng, nếu không: None."""
    khop = MAU_SHEET.fullmatch(bo_dau(ten))
    if not khop:
        return None
    thang, nam = int(khop.group(1)), khop.group(2)
    if not 1 <= thang <= 12 or (nam and int(nam) != NAM):
        return None
    return thang


def tim_dong_tieu_de(bang, so_dong=10):
    """Dòng đầu tiên (trong 10 dòng đầu) có ít nhất 3 tên cột quen thuộc."""
    for i in range(min(so_dong, len(bang))):
        quen = {TEN_COT.get(khoa(o)) for o in bang.iloc[i]} - {None}
        if len(quen) >= 3:
            return i
    return None


def doc_ngay(o):
    """Ô ngày thật giữ nguyên; ô chữ chỉ đọc theo kiểu ngày/tháng/năm."""
    if isinstance(o, datetime):
        return pd.Timestamp(o)
    if isinstance(o, str):
        try:
            return pd.Timestamp(datetime.strptime(o.strip(), "%d/%m/%Y"))
        except ValueError:
            return pd.NaT
    return pd.NaT


def doc_tien(o):
    """Ô số giữ nguyên; ô chữ '1.250.000' hay '1.250.000 đ' -> 1250000."""
    if isinstance(o, (int, float)) and not pd.isna(o):
        return int(round(o))
    if isinstance(o, str) and re.fullmatch(r"\s*[\d.]+\s*đ?\s*", o):
        return int(o.replace(".", "").replace("đ", ""))
    return None


def so_vn(so):
    """1250000 -> '1.250.000' (dấu chấm phân cách hàng nghìn)."""
    return f"{int(so):,}".replace(",", ".")
