"""Các hàm chuẩn hóa chỉ để SO SÁNH dòng trùng. Dữ liệu gốc không bị sửa."""
import re
import unicodedata

COT_BAT_BUOC = ["Họ tên", "SĐT", "Email", "Tỉnh/Thành"]

# Mỗi lớp nới lỏng thêm một bước so với lớp trước
TEN_LOP = ["Giống y hệt", "Khác dấu cách", "Khác hoa thường",
           "Thiếu dấu tiếng Việt", "Khác kiểu gõ SĐT"]


def gon_dau_cach(chu):
    """Bỏ dấu cách đầu cuối, thu nhiều dấu cách thành một (kể cả tab, NBSP)."""
    return " ".join(str(chu).split())


def bo_dau(chu):
    """'Nguyễn Đức' -> 'Nguyen Duc'."""
    chu = chu.replace("đ", "d").replace("Đ", "D")
    tach = unicodedata.normalize("NFD", chu)
    return "".join(c for c in tach if not unicodedata.combining(c))


def khoa_sdt(chu):
    """Giữ lại chữ số, đưa +84 hoặc 84 về số 0, bù số 0 bị Excel làm mất."""
    so = re.sub(r"\D", "", str(chu))
    if so.startswith("84") and len(so) == 11:
        so = "0" + so[2:]
    elif len(so) == 9:
        so = "0" + so
    return so


def khoa_o(cot, gia_tri, lop):
    """Khóa so sánh của một ô ở lớp 0 (giữ nguyên) đến lớp 4 (nới lỏng nhất)."""
    chu = str(gia_tri)
    if lop >= 1:
        chu = unicodedata.normalize("NFC", gon_dau_cach(chu))
    if lop >= 2:
        chu = chu.casefold()
    if lop >= 3:
        chu = bo_dau(chu)
    if lop >= 4 and cot == "SĐT":
        chu = khoa_sdt(chu)
    return chu


def tim_ly_do(dong_xoa, dong_giu):
    """Lớp nhẹ nhất mà hai dòng bắt đầu giống nhau ở cả 4 cột so sánh."""
    for cot in COT_BAT_BUOC:
        if (dong_xoa[cot] == "") != (dong_giu[cot] == ""):
            return "Thiếu ô dữ liệu"
    for lop, ten in enumerate(TEN_LOP):
        if all(khoa_o(c, dong_xoa[c], lop) == khoa_o(c, dong_giu[c], lop)
               for c in COT_BAT_BUOC):
            return ten
    return "Khác nhau"
