"""Quy định phép năm MẪU của một công ty giả định, không phải tư vấn pháp lý.
Mô phỏng theo Bộ luật Lao động 2019: Điều 113 (12 ngày; làm chưa đủ 12 tháng
thì tính theo tỷ lệ) và Điều 114 (cứ đủ 5 năm làm việc thì thêm 1 ngày)."""
from datetime import date

NAM = 2026
NGAY_CHOT = date(2026, 11, 20)     # ngày chốt số liệu của báo cáo
PHEP_CO_BAN = 12                   # Điều 113: điều kiện làm việc bình thường
SO_NAM_MOI_BAC = 5                 # Điều 114: cứ đủ 5 năm thì thêm 1 ngày
NGAY_TINH_THANG = 15               # vào làm sau ngày 15: tháng đó không tính
NGAY_LAM_VIEC = {0, 1, 2, 3, 4}    # thứ Hai đến thứ Sáu
NHAC_CON_NHIEU = 5                 # còn từ 5 ngày trở lên: nhắc lên lịch nghỉ


def tham_nien(ngay_vao: date, nam: int = NAM) -> int:
    """Số năm làm việc tròn, tính đến ngày 31/12 của năm đang xét."""
    return max(nam - ngay_vao.year, 0)


def so_thang(ngay_vao: date, nam: int = NAM) -> int:
    """Số tháng được tính phép trong năm đang xét."""
    if ngay_vao.year < nam:
        return 12
    if ngay_vao.year > nam:
        return 0
    return 12 - ngay_vao.month + (ngay_vao.day <= NGAY_TINH_THANG)


def phep_duoc_huong(ngay_vao: date, nam: int = NAM) -> int:
    them = tham_nien(ngay_vao, nam) // SO_NAM_MOI_BAC
    ca_nam = PHEP_CO_BAN + them
    thang = so_thang(ngay_vao, nam)
    return int(ca_nam * thang / 12 + 0.5)   # làm tròn: phần lẻ từ 0,5 lên 1


if __name__ == "__main__":
    print(f"Quy định mẫu năm {NAM}: thử 7 ngày vào làm")
    for ngay in [date(2015, 6, 1), date(2021, 12, 1), date(2022, 1, 10),
                 date(2026, 3, 10), date(2026, 3, 20), date(2026, 9, 1),
                 date(2026, 12, 16)]:
        print(f"Vào {ngay:%d/%m/%Y}: thâm niên {tham_nien(ngay):>2} năm, "
              f"{so_thang(ngay):>2} tháng → {phep_duoc_huong(ngay):>2} ngày")
