"""Tách 1 file Excel đơn hàng thành nhiều file theo điều kiện.

Cách dùng: python tach_file.py [file_nguon.xlsx]
Mọi kiểm tra đầu vào chạy trước; lỗi thì dừng và không ghi file nào.
"""
import sys
from pathlib import Path

import pandas as pd

from cau_hinh import COT_BAT_BUOC, NGUONG_DON_LON
from tach_ham import (chuan_hoa_chi_nhanh, ghi_excel, so_vn, ten_an_toan,
                      ten_sheet)

nguon = Path(sys.argv[1] if len(sys.argv) > 1 else "don_hang_thang_10.xlsx")
RA = Path("ket_qua")


def dung(*dong):
    print("LỖI:", *dong, sep="\n")
    print("Không ghi file nào. Hãy sửa file nguồn rồi chạy lại.")
    sys.exit(1)


df = pd.read_excel(nguon)
print(f"Đọc {nguon.name}: {so_vn(len(df))} dòng, {len(df.columns)} cột")

# --- Kiểm tra đầu vào ---
thieu = [c for c in COT_BAT_BUOC if c not in df.columns]
if thieu:
    dung("Thiếu cột: " + ", ".join(thieu))

trong = df["Chi nhánh"].isna() | df["Chi nhánh"].astype(str).str.strip().eq("")
if trong.any():
    so_dong = [int(i) + 2 for i in df.index[trong]]  # +2: bỏ dòng tiêu đề
    dung(f"{len(so_dong)} dòng không có chi nhánh.",
         "Dòng Excel số: " + ", ".join(map(str, so_dong)))

if df["Doanh thu"].isna().any() or not pd.api.types.is_numeric_dtype(
        df["Doanh thu"]):
    dung("Cột Doanh thu có ô trống hoặc ô không phải số.")

try:
    moi = chuan_hoa_chi_nhanh(df["Chi nhánh"])
except ValueError as loi:
    dung(str(loi), "Thêm tên này vào danh sách chi nhánh nếu nó hợp lệ.")
doi = int((df["Chi nhánh"] != moi).sum())
df["Chi nhánh"] = moi
print(f"Chuẩn hóa tên chi nhánh: sửa {doi} dòng, "
      f"còn {df['Chi nhánh'].nunique()} chi nhánh")

# --- 1) Tách theo chi nhánh: mỗi chi nhánh một file ---
print("1) Tách theo chi nhánh")
for cn, phan in df.groupby("Chi nhánh"):
    duong = RA / "theo_chi_nhanh" / f"{nguon.stem} - {ten_an_toan(cn)}.xlsx"
    ghi_excel(duong, {"Đơn hàng": phan})
    print(f"  {cn:<16}{so_vn(len(phan)):>5} dòng -> {duong.name}")

# --- 2) Tách theo nhân viên: thư mục theo chi nhánh, mỗi người một file ---
print("2) Tách theo nhân viên")
co_nv = df["Mã NV"].notna()
so_file = 0
for (cn, ma), phan in df[co_nv].groupby(["Chi nhánh", "Mã NV"]):
    ten = phan["Nhân viên"].iloc[0]
    duong = RA / "theo_nhan_vien" / ten_an_toan(cn) / (
        f"{ma} - {ten_an_toan(ten)}.xlsx")
    ghi_excel(duong, {"Đơn hàng": phan})
    so_file += 1
print(f"  {so_file} file nhân viên, chia theo thư mục chi nhánh")
chua = df[~co_nv]
ghi_excel(RA / "theo_nhan_vien" / "chua_phan_cong.xlsx",
          {"Chưa phân công": chua})
print(f"  {len(chua)} dòng chưa có nhân viên -> chua_phan_cong.xlsx")

# --- 3) Tách theo điều kiện: đơn lớn và đơn thường ---
print(f"3) Tách theo điều kiện: doanh thu từ {so_vn(NGUONG_DON_LON)} đồng")
lon = df["Doanh thu"] >= NGUONG_DON_LON
ghi_excel(RA / "theo_dieu_kien" / "don_lon.xlsx", {"Đơn lớn": df[lon]})
ghi_excel(RA / "theo_dieu_kien" / "don_thuong.xlsx",
          {"Đơn thường": df[~lon]})
print(f"  đơn lớn: {so_vn(lon.sum())} dòng | đơn thường: "
      f"{so_vn((~lon).sum())} dòng")

# --- 4) Một file, mỗi kênh bán một sheet ---
print("4) Một file, mỗi kênh bán một sheet")
nhom = dict(list(df.groupby("Kênh bán")))
ten_sheets = [ten_sheet(k) for k in nhom]
if len(set(ten_sheets)) < len(ten_sheets):
    dung("Hai kênh bán có tên sheet trùng nhau sau khi bỏ ký tự cấm.")
ghi_excel(RA / "theo_kenh_ban.xlsx", nhom)
for k, phan in nhom.items():
    print(f"  {k:<12}-> sheet {ten_sheet(k)!r}: {so_vn(len(phan))} dòng")
print(f"Xong. Mọi file nằm trong thư mục {RA}/")
