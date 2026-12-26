"""Các hàm khớp tên cột và chuẩn hóa số điện thoại, dùng chung cho mọi script."""
import difflib
import json
import re
import unicodedata
from pathlib import Path

TEN_HIEN_THI = {"ma_kh": "Mã KH", "ten_kh": "Tên khách hàng", "sdt": "SĐT",
                "email": "Email", "tinh": "Tỉnh/Thành",
                "so_tien_no": "Số tiền nợ", "han_tt": "Hạn thanh toán"}
BAT_BUOC = ["ma_kh", "ten_kh", "sdt", "so_tien_no"]
FILE_TU_DIEN = "tu_dien_cot.json"          # từ điển gốc
FILE_DA_DUYET = "tu_dien_da_duyet.json"    # tên mới, người đã duyệt


def khoa(ten):
    """'Số điện thoại' -> 'so dien thoai'; 'SoTienNo' -> 'so tien no'."""
    s = str(ten)
    s = "".join(" " + c if i and c.isupper() and s[i - 1].islower() else c
                for i, c in enumerate(s))            # 'TenKH' -> 'Ten KH'
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")  # bỏ dấu
    s = re.sub(r"\(.*?\)", " ", s.lower())       # bỏ phần trong ngoặc
    s = re.sub(r"[^a-z0-9]+", " ", s)             # ký hiệu -> dấu cách
    return " ".join(s.split())


def doc_tu_dien():
    """Đọc 2 file từ điển, đảo thành {cách viết: cột chuẩn}."""
    tra = {}
    for ten_file in [FILE_TU_DIEN, FILE_DA_DUYET]:
        if not Path(ten_file).exists():
            continue
        for chuan, cac_cach in json.load(open(ten_file, "rb")).items():
            for cach in cac_cach:
                k = khoa(cach)
                if tra.get(k, chuan) != chuan:
                    raise ValueError(f"'{cach}' thuộc cả {tra[k]} và {chuan}")
                tra[k] = chuan
    return tra


def goi_y(ten, tra):
    """Tìm cách viết gần giống nhất trong từ điển. Chỉ GỢI Ý, không tự áp."""
    k = khoa(ten)
    diem = {c: difflib.SequenceMatcher(None, k, c).ratio() for c in tra}
    gan_nhat = max(diem, key=diem.get)
    return tra[gan_nhat], gan_nhat, diem[gan_nhat]


def chuan_hoa_sdt(o):
    """Trả về (số 10–11 chữ số bắt đầu bằng 0, hợp lệ hay không)."""
    if o is None or (isinstance(o, float) and o != o):   # ô trống
        return None, False
    if isinstance(o, float):
        o = int(o)
    so = re.sub(r"\D", "", str(o))
    if so.startswith("84") and len(so) in (11, 12):    # +84 912...
        so = "0" + so[2:]
    elif len(so) in (9, 10) and not so.startswith("0"):  # ô số mất số 0
        so = "0" + so
    hop_le = (len(so) == 10 and so[1] in "35789") or \
             (len(so) == 11 and so.startswith("02"))
    return so, hop_le


def so_vn(n):
    """1234567 -> '1.234.567'."""
    return f"{int(n):,}".replace(",", ".")
