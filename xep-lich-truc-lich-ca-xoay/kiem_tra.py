"""Mở lại file Excel vừa tạo và soát luật độc lập, không tin lời in ra."""
import sys
from datetime import date

from openpyxl import load_workbook

from luat import chenh_lech, doc_du_lieu, kiem_tra, thong_ke
from quy_dinh import FILE_NGHI, FILE_NHAN_VIEN, NAM, THANG

ten_file = sys.argv[1] if len(sys.argv) > 1 else f"lich_ca_T{THANG:02d}_{NAM}.xlsx"
nv, nghi = doc_du_lieu(FILE_NHAN_VIEN, FILE_NGHI)
ws = load_workbook(ten_file)["Lịch tháng"]
dau = [o.value for o in ws[1]]
lich, o_p = {}, 0
for dong in ws.iter_rows(min_row=2, values_only=True):
    m = dong[0]
    for tieu_de, gt in zip(dau[2:], dong[2:]):
        if not str(tieu_de).split("\n")[0].isdigit():
            continue                                  # bỏ cột Tổng, Đêm
        ngay = date(NAM, THANG, int(str(tieu_de).split("\n")[0]))
        if gt == "P":
            o_p += 1
        elif gt:
            lich[(m, ngay)] = gt
print(f"Đọc lại {ten_file}: {len(lich)} ca, {o_p} ô P (nghỉ đã duyệt)")
loi = kiem_tra(lich, nv, nghi)
for luat, ds in loi.items():
    print(f"  {luat:<34}{len(ds):>3} vi phạm")
tk = thong_ke(lich, nv)
khop = all(tk[m]["Tổng"] == dong[-2] for m, dong in zip(
    nv, ws.iter_rows(min_row=2, values_only=True)))
print(f"Cột Tổng trong file khớp với số ca đếm lại: {'có' if khop else 'KHÔNG'}")
a, b = chenh_lech(tk, nv, "Tổng")
print(f"Tổng ca mỗi người: từ {a} đến {b}")
