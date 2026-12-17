"""Code MINH HỌA kiểu hay nhận được khi đề bài chỉ có một câu (de_bai_ngan.txt).
Đề không nói sheet nào, tiêu đề ở dòng nào, nên code dùng mặc định của pandas.
Lần 2 chạy kèm tên sheet và dòng tiêu đề (sau khi báo lỗi cho AI)."""
import json
import sys

import pandas as pd

FILE = "doanh_so_T11_2026.xlsx"
sheet = sys.argv[1] if len(sys.argv) > 1 else 0         # mặc định: sheet đầu
header = int(sys.argv[2]) if len(sys.argv) > 2 else 0   # mặc định: dòng 1

df = pd.read_excel(FILE, sheet_name=sheet, header=header)
df["Thành tiền"] = pd.to_numeric(df["Thành tiền"], errors="coerce")

theo_cn = df.groupby("Chi nhánh")["Thành tiền"].sum()
print("Doanh số theo chi nhánh:")
for cn, tien in theo_cn.items():
    print(f"  {cn:<10} {tien:>15,.0f}".replace(",", "."))
tong = df["Thành tiền"].sum()
print(f"Tổng doanh số: {tong:,.0f} đồng".replace(",", "."))

# (dòng dưới chỉ để lưu kết quả, so sánh trong video)
json.dump({k: int(v) for k, v in theo_cn.items()} | {"_tong": int(tong)},
          open("ket_qua_de_ngan.json", "w", encoding="utf-8"),
          ensure_ascii=False)
