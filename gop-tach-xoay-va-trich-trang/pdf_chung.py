"""Các hàm dùng chung cho mọi bước: mở PDF an toàn, đọc chuỗi trang, bỏ dấu."""
import re
import unicodedata
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

FONT_THUONG = Path("fonts/BeVietnamPro-Regular.ttf")
FONT_DAM = Path("fonts/BeVietnamPro-Bold.ttf")


def so_vn(so):
    """1250000 -> '1.250.000' (dấu chấm ngăn cách hàng nghìn)."""
    return f"{int(so):,}".replace(",", ".")


def bo_dau(chu):
    """'Nguyễn Thị Hà' -> 'Nguyen_Thi_Ha' (an toàn để đặt tên file)."""
    chu = chu.replace("đ", "d").replace("Đ", "D")
    chu = unicodedata.normalize("NFD", chu)
    chu = "".join(c for c in chu if unicodedata.category(c) != "Mn")
    return re.sub(r"[^A-Za-z0-9]+", "_", chu).strip("_")


def mo_pdf(duong_dan):
    """Trả về (reader, None) nếu mở được, hoặc (None, lý do) nếu không."""
    duong_dan = Path(duong_dan)
    if not duong_dan.exists():
        return None, "không tìm thấy file"
    try:
        reader = PdfReader(duong_dan)
        if reader.is_encrypted:
            return None, "có mật khẩu, cần mở khóa trước"
        len(reader.pages)                      # đọc thử danh sách trang
    except (PdfReadError, ValueError) as loi:
        return None, f"file hỏng ({type(loi).__name__})"
    return reader, None


def la_trang_ngang(trang):
    """Trang đang hiển thị nằm ngang (rộng hơn cao), có tính cả cờ xoay."""
    rong, cao = trang.mediabox.width, trang.mediabox.height
    if trang.rotation % 180:
        rong, cao = cao, rong
    return rong > cao


def doc_chuoi_trang(chuoi, tong):
    """'1-3, 7, 10-' -> [1, 2, 3, 7, 10, ..., tong] (giống hộp thoại in)."""
    trang = []
    for phan in chuoi.replace(" ", "").split(","):
        if not phan:
            continue
        if "-" in phan:
            dau, cuoi = phan.split("-", 1)
            a = int(dau) if dau else 1
            b = int(cuoi) if cuoi else tong
        else:
            a = b = int(phan)
        if not 1 <= a <= b <= tong:
            raise ValueError(f"'{phan}' không hợp lệ: file chỉ có trang 1-{tong}")
        trang += range(a, b + 1)
    return trang


def rut_gon(ds):
    """[1, 2, 3, 7, 9, 10] -> '1-3, 7, 9-10' (để in danh sách trang cho gọn)."""
    nhom, ds = [], sorted(ds)
    for so in ds:
        if nhom and so == nhom[-1][1] + 1:
            nhom[-1][1] = so
        else:
            nhom.append([so, so])
    return ", ".join(f"{a}" if a == b else f"{a}-{b}" for a, b in nhom)


def chu_chuan(chu):
    """Chuẩn hóa chữ để so khớp: dựng sẵn dấu, gộp khoảng trắng, chữ thường."""
    chu = unicodedata.normalize("NFC", chu or "")
    return re.sub(r"\s+", " ", chu).strip().casefold()
