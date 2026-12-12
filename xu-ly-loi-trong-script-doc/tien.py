"""Đổi chuỗi số tiền kiểu Việt Nam ("1.250.000") thành số nguyên đồng."""


def doc_so_tien(chuoi):
    """'1.250.000' -> 1250000. Sai dạng: Python báo ValueError."""
    sach = chuoi.strip().replace(".", "")
    return int(sach)
