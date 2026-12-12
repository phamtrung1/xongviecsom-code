"""Các hàm bỏ dấu, chuẩn hóa tên, số điện thoại và tạo khóa khách hàng."""
import re
import unicodedata


def bo_dau(chu):
    """Bỏ dấu tiếng Việt: 'Đặng Thị Hương' -> 'Dang Thi Huong'."""
    chu = str(chu).replace("đ", "d").replace("Đ", "D")   # đ không tách được
    chu = unicodedata.normalize("NFD", chu)              # tách chữ và dấu
    chu = "".join(k for k in chu if unicodedata.category(k) != "Mn")
    return unicodedata.normalize("NFC", chu)


def ten_gon(ten):
    """Tên để so sánh: không dấu, viết thường, một dấu cách giữa các từ."""
    chu = bo_dau(ten).lower()
    return " ".join(re.sub(r"[^a-z]+", " ", chu).split())


def chuan_sdt(o):
    """Đưa số điện thoại về dạng 10 số bắt đầu bằng 0; sai thì trả về ''."""
    if o is None or (isinstance(o, float) and o != o):   # ô trống
        return ""
    if isinstance(o, float) and o.is_integer():
        o = int(o)
    so = re.sub(r"\D", "", str(o))
    if len(so) == 11 and so.startswith("84"):             # +84 912 345 678
        so = "0" + so[2:]
    elif len(so) == 9 and so[0] != "0":                   # mất số 0 đầu
        so = "0" + so
    return so if re.fullmatch(r"0\d{9}", so) else ""


def khoa_khach(ten, sdt):
    """Khóa nhận diện một khách: tên không dấu + số điện thoại chuẩn."""
    return f"{ten_gon(ten)}|{sdt}"


def chu_cai_dau(ten, toi_da=4):
    """Chữ cái đầu mỗi từ: 'Nguyễn Văn An' -> 'NVA'."""
    return "".join(t[0] for t in ten_gon(ten).split()).upper()[:toi_da]
