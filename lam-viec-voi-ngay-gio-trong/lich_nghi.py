"""Lịch làm việc của một công ty giả định: thứ trong tuần, ngày lễ, nghỉ bù."""
import csv
from datetime import date, datetime, timedelta

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy",
       "Chủ nhật"]                      # weekday(): Thứ Hai = 0 ... CN = 6
NGAY_LAM_VIEC = {0, 1, 2, 3, 4}         # công ty làm từ Thứ Hai đến Thứ Sáu
TU_NGAY, DEN_NGAY = date(2027, 4, 19), date(2027, 8, 31)  # lịch đã soát
FILE_NGHI_THEM = "ngay_nghi_them.csv"   # Tết, Giỗ Tổ, ngày nghỉ riêng...


def doc_ngay(chuoi):
    """'29/04/2027' -> date. Sai định dạng hoặc ngày không có -> ValueError."""
    return datetime.strptime(chuoi.strip(), "%d/%m/%Y").date()


def viet_ngay(d):
    return f"{THU[d.weekday()]} {d:%d/%m/%Y}"


def le_co_dinh(nam):
    """Ngày lễ theo dương lịch, năm nào cũng trùng ngày."""
    return {date(nam, 1, 1): "Tết Dương lịch",
            date(nam, 4, 30): "Ngày Chiến thắng",
            date(nam, 5, 1): "Ngày Quốc tế lao động",
            date(nam, 9, 2): "Quốc khánh"}


def doc_nghi_them(duong_dan=FILE_NGHI_THEM):
    with open(duong_dan, encoding="utf-8-sig") as f:
        return {doc_ngay(r["Ngày"]): r["Lý do"] for r in csv.DictReader(f)}


def lap_lich_nghi(nam):
    nghi = le_co_dinh(nam)
    nghi.update(doc_nghi_them())
    for d, ly_do in sorted(le_co_dinh(nam).items()):
        if d.weekday() not in NGAY_LAM_VIEC:   # lễ trùng ngày nghỉ tuần
            bu = d + timedelta(days=1)
            while bu.weekday() not in NGAY_LAM_VIEC or bu in nghi:
                bu += timedelta(days=1)
            nghi[bu] = f"Nghỉ bù {ly_do}"
    return nghi


LICH_NGHI = lap_lich_nghi(TU_NGAY.year)


def la_ngay_lam_viec(d):
    if not TU_NGAY <= d <= DEN_NGAY:
        raise ValueError(f"{d:%d/%m/%Y} nằm ngoài lịch nghỉ đã nhập "
                         f"({TU_NGAY:%d/%m/%Y} đến {DEN_NGAY:%d/%m/%Y})")
    return d.weekday() in NGAY_LAM_VIEC and d not in LICH_NGHI


def cong_ngay_lam_viec(bat_dau, so_ngay):
    """Ngày làm việc thứ so_ngay sau bat_dau (không tính ngày bat_dau)."""
    d = bat_dau
    while so_ngay > 0:
        d += timedelta(days=1)
        if la_ngay_lam_viec(d):
            so_ngay -= 1
    return d


def dem_ngay_lam_viec(tu, den):
    """Số ngày làm việc sau ngày tu, tính đến hết ngày den."""
    dem, d = 0, tu
    while d < den:
        d += timedelta(days=1)
        dem += la_ngay_lam_viec(d)
    return dem
