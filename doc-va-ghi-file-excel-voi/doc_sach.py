"""Thao tác 5-8: đọc phần cần, giữ kiểu mã, ô '-', ngày dạng chữ."""
import pandas as pd

FILE = "du_lieu/xuat_kho_Q3_2026.xlsx"
CHUNG = dict(header=3, skipfooter=1)

# [5] Chỉ đọc vài cột (theo chữ cái cột Excel) và vài dòng đầu
nho = pd.read_excel(FILE, sheet_name="Tháng 7", header=3,
                    usecols="A,C,E,G", nrows=4)
print(f"[5] usecols='A,C,E,G', nrows=4: {nho.shape[0]} dòng x"
      f" {nho.shape[1]} cột")
print(nho.to_string(index=False))

# [6] Mã NV là ô số, có ô trống -> pandas đổi cả cột sang số thực
t7 = pd.read_excel(FILE, sheet_name="Tháng 7", **CHUNG)
print(f"[6] Mặc định: Mã NV kiểu {t7['Mã NV'].dtype},"
      f" ví dụ {t7['Mã NV'].iloc[0]}")
t7 = pd.read_excel(FILE, sheet_name="Tháng 7", dtype={"Mã NV": str}, **CHUNG)
print(f"    dtype={{'Mã NV': str}}: ví dụ '{t7['Mã NV'].iloc[0]}',"
      f" ô trống vẫn trống: {t7['Mã NV'].isna().sum()} ô")

# [7] Ô Đơn giá ghi '-' làm cả cột thành chữ, không cộng được
print(f"[7] Mặc định: Đơn giá kiểu {t7['Đơn giá'].dtype}")
try:
    t7["Đơn giá"].sum()
except TypeError:
    print("    Cộng cột Đơn giá -> TypeError (cộng số với chữ '-')")
t7 = pd.read_excel(FILE, sheet_name="Tháng 7", na_values={"Đơn giá": ["-"]},
                   **CHUNG)
print(f"    na_values={{'Đơn giá': ['-']}}: kiểu {t7['Đơn giá'].dtype},"
      f" {t7['Đơn giá'].isna().sum()} ô thành ô trống")

# [8] Tháng 9 gõ ngày dạng chữ: chuyển, ghi rõ định dạng ngày/tháng/năm
t9 = pd.read_excel(FILE, sheet_name="Tháng 9", **CHUNG)
print(f"[8] Ngày tháng 7: {t7['Ngày'].dtype} · Ngày tháng 9:"
      f" {t9['Ngày'].dtype}, ví dụ '{t9['Ngày'].iloc[0]}'")
t9["Ngày"] = pd.to_datetime(t9["Ngày"], format="%d/%m/%Y", errors="coerce")
print(f"    Sau to_datetime(format='%d/%m/%Y'): {t9['Ngày'].dtype},"
      f" {t9['Ngày'].isna().sum()} ô không đọc được")
thu = pd.Series(["05/09/2026", "31/09/2026", "5/9/2026"])
doc = pd.to_datetime(thu, format="%d/%m/%Y", errors="coerce")
for chu, ngay in zip(thu, doc):
    ket_qua = "KHÔNG HỢP LỆ" if pd.isna(ngay) else ngay.date()
    print(f"    '{chu}' -> {ket_qua}")
