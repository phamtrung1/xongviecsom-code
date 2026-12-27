"""Bản đã sửa sau khi thử trên dữ liệu giả.

Tổng thu nhập (lương cơ bản + phụ cấp) theo phòng ban và danh sách hợp đồng
hết hạn trong 60 ngày kể từ ngày mốc. Cách dùng: python tinh_luong.py <file>
"""
import sys
from pathlib import Path

import pandas as pd

MOC = pd.Timestamp("2026-12-01")
SO_NGAY = 60


def ve_so(v):                       # 9200000, "9.200.000", ô trống -> số
    if pd.isna(v):
        return 0
    return int(str(v).replace(".", "")) if isinstance(v, str) else int(v)


file = Path(sys.argv[1])
df = pd.read_excel(file, dtype={"Mã NV": str})
print(f"Đọc {file.name}: {len(df)} dòng")
dang_chu = df["Lương cơ bản"].map(lambda v: isinstance(v, str)).sum()
trong = df["Phụ cấp"].isna().sum()
thua = (df["Phòng ban"] != df["Phòng ban"].str.strip()).sum()
for c in ("Lương cơ bản", "Phụ cấp"):
    df[c] = df[c].map(ve_so)
df["Phòng ban"] = df["Phòng ban"].str.strip()
trung = df[df["Mã NV"].duplicated(keep=False)]
print(f"  Lương dạng chữ đã đổi sang số : {dang_chu} ô")
print(f"  Phụ cấp trống, tính là 0      : {trong} ô")
print(f"  Phòng ban có dấu cách thừa    : {thua} ô (đã bỏ)")
if len(trung):
    print(f"  CẢNH BÁO mã NV trùng: {', '.join(sorted(set(trung['Mã NV'])))}"
          " (cần kiểm tra, chưa gộp)")

df["Thu nhập"] = df["Lương cơ bản"] + df["Phụ cấp"]
bang = df.groupby("Phòng ban").agg(**{
    "Số người": ("Mã NV", "count"), "Tổng thu nhập": ("Thu nhập", "sum")})
bang = bang.sort_values("Tổng thu nhập", ascending=False)
so = lambda x: f"{x:,}".replace(",", ".")
print(f"{'Phòng ban':<22}{'Số người':>9}{'Tổng thu nhập (đồng)':>24}")
for ten, r in bang.iterrows():
    print(f"{ten:<22}{r['Số người']:>9}{so(r['Tổng thu nhập']):>24}")
print(f"{'Cộng':<22}{bang['Số người'].sum():>9}"
      f"{so(bang['Tổng thu nhập'].sum()):>24}")

con = (pd.to_datetime(df["Ngày hết hạn HĐ"]) - MOC).dt.days
han = df[con.between(0, SO_NGAY)]
print(f"HĐ hết hạn từ {MOC:%d/%m/%Y} đến hết {SO_NGAY} ngày: {len(han)}")
Path("ket_qua").mkdir(exist_ok=True)
bang.to_csv(f"ket_qua/tong_hop_{file.stem}.csv")
print(f"Đã ghi ket_qua/tong_hop_{file.stem}.csv")
