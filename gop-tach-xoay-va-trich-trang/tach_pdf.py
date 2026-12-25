"""TÁCH: cắt file scan đã xoay thành từng file hồ sơ theo nhân viên.

Kế hoạch tách nằm trong một file CSV (có thể lập trong Excel rồi lưu CSV):
Mã NV, Họ tên, Từ trang, Đến trang. Script kiểm tra kế hoạch TRƯỚC khi cắt:
không trang nào thuộc hai người, không trang nào bị bỏ sót.
"""
import csv
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from pdf_chung import bo_dau, rut_gon

NGUON = Path("ket_qua/scan_da_xoay.pdf")
KE_HOACH = Path(sys.argv[1] if len(sys.argv) > 1 else "du_lieu/tach_trang.csv")
THU_MUC_RA = Path("ket_qua/ho_so_nhan_vien")


def kiem_tra_ke_hoach(cac_dong, tong):
    loi, chu_cua = [], {}
    for d in cac_dong:
        tu, den = int(d["Từ trang"]), int(d["Đến trang"])
        if not 1 <= tu <= den <= tong:
            loi.append(f"{d['Mã NV']}: trang {tu}-{den} ngoài phạm vi 1-{tong}")
            continue
        for t in range(tu, den + 1):
            if t in chu_cua:
                loi.append(f"Trang {t}: vừa của {chu_cua[t]}"
                           f" vừa của {d['Mã NV']}")
            chu_cua[t] = d["Mã NV"]
    sot = [t for t in range(1, tong + 1) if t not in chu_cua]
    if sot:
        loi.append(f"Trang chưa thuộc ai: {rut_gon(sot)}")
    return loi


reader = PdfReader(NGUON)
tong = len(reader.pages)
with open(KE_HOACH, encoding="utf-8-sig") as f:
    cac_dong = list(csv.DictReader(f))
print(f"{NGUON.name}: {tong} trang · kế hoạch {KE_HOACH.name}:"
      f" {len(cac_dong)} nhân viên")

loi = kiem_tra_ke_hoach(cac_dong, tong)
if loi:
    print("DỪNG: kế hoạch tách có lỗi, chưa cắt file nào.")
    for dong in loi:
        print(f"  - {dong}")
    sys.exit(1)

THU_MUC_RA.mkdir(parents=True, exist_ok=True)
for d in cac_dong:
    tu, den = int(d["Từ trang"]), int(d["Đến trang"])
    tach = PdfWriter()
    tach.append(reader, pages=(tu - 1, den))     # (đầu, cuối) tính từ 0
    ten_file = f"{d['Mã NV']}_{bo_dau(d['Họ tên'])}.pdf"
    tach.write(THU_MUC_RA / ten_file)
    print(f"  {ten_file:<30} trang {tu:>2}-{den:<2} ({den - tu + 1} trang)")
print(f"Đã tách {len(cac_dong)} file vào {THU_MUC_RA}/")
