"""Các hàm đọc ô, tìm dòng tên cột và phân loại khoản mục cho sổ quỹ tiền mặt."""
import re
import unicodedata
from datetime import datetime

import pandas as pd

# Tên cột từng gặp (đã bỏ dấu, viết thường) -> tên chuẩn
TEN_COT = {
    "ngay": "ngay", "ngay thang": "ngay",
    "so phieu": "so_phieu", "so ct": "so_phieu",
    "dien giai": "dien_giai", "noi dung": "dien_giai",
    "thu": "thu", "so tien thu": "thu", "phieu thu": "thu",
    "chi": "chi", "so tien chi": "chi", "phieu chi": "chi",
    "ton": "ton", "ton quy": "ton",
}
COT_BAT_BUOC = ["ngay", "so_phieu", "dien_giai", "thu", "chi", "ton"]

# Luật phân loại: dò từ trên xuống, khớp luật nào trước thì lấy luật đó
LUAT_THU = [
    ("Thu bán hàng", ["ban hang", "khach le", "doanh thu"]),
    ("Rút ngân hàng nhập quỹ", ["rut ngan hang", "rut tien gui"]),
    ("Hoàn tạm ứng", ["hoan ung", "hoan tam ung"]),
]
LUAT_CHI = [
    ("Nộp tiền vào ngân hàng", ["nop ngan hang", "nop tien vao ngan hang"]),
    ("Tiếp khách", ["tiep khach", "cafe", "an trua"]),
    ("Văn phòng phẩm", ["van phong pham", "vpp", "giay a4", "muc in"]),
    ("Điện, nước, internet", ["dien", "nuoc", "internet"]),
    ("Vận chuyển", ["van chuyen", "ship", "xang", "giao hang"]),
    ("Lương, tạm ứng", ["luong", "tam ung"]),
    ("Sửa chữa, bảo trì", ["sua chua", "bao tri"]),
]
KHAC = {"thu": "Thu khác", "chi": "Chi khác"}


def khoa(chu):
    """Chữ -> khóa so sánh: bỏ dấu, viết thường, ký hiệu thành dấu cách."""
    s = str(chu).replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def tim_dong_tieu_de(bang):
    """Dòng tên cột = dòng đầu tiên (trong 12 dòng đầu) có >= 4 tên quen."""
    for i in range(min(12, len(bang))):
        so_quen = sum(khoa(o) in TEN_COT for o in bang.iloc[i] if not pd.isna(o))
        if so_quen >= 4:
            return i
    return None


def doc_so(o):
    """Ô tiền -> số nguyên (đồng). Ô trống hoặc dấu gạch -> None."""
    if pd.isna(o):
        return None
    if isinstance(o, (int, float)):
        return int(round(o))
    so = re.sub(r"\D", "", str(o))
    return int(so) if so else None


def doc_ngay(o):
    """Ô ngày -> datetime. Ô chữ chỉ đọc theo thứ tự ngày/tháng/năm."""
    if isinstance(o, (datetime, pd.Timestamp)):
        return pd.Timestamp(o).to_pydatetime()
    m = re.fullmatch(r"\s*(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\s*", str(o))
    if not m:
        return None
    ngay, thang, nam = map(int, m.groups())
    try:
        return datetime(nam, thang, ngay)
    except ValueError:
        return None


def phan_loai(dien_giai, huong):
    """(khoản mục, có khớp từ khóa không). huong là 'thu' hoặc 'chi'."""
    chu = f" {khoa(dien_giai)} "
    for ten, tu_khoa in (LUAT_THU if huong == "thu" else LUAT_CHI):
        if any(f" {t} " in chu for t in tu_khoa):
            return ten, True
    return KHAC[huong], False


def so_vn(n):
    """1250000 -> '1.250.000' (dấu chấm phân cách hàng nghìn)."""
    return f"{int(n):,}".replace(",", ".")
