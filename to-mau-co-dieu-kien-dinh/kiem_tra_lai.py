"""Mở lại file vừa ghi, đọc các luật thật trong file, đối chiếu với dữ liệu."""
import pandas as pd
from openpyxl import load_workbook

FILE = "bao_cao_cong_no.xlsx"
ws = load_workbook(FILE).active
print(f"Đọc lại {FILE}")
print(f"Cố định {ws.freeze_panes} · lọc {ws.auto_filter.ref} · "
      f"in lặp dòng {ws.print_title_rows}")
print("Kiểu hiển thị dòng 2:")
for t in ("Ngày lập", "Số tiền", "Tỷ lệ đã thu", "Quá hạn (ngày)"):
    o = next(c for c in ws[1] if c.value == t)
    c2 = ws.cell(2, o.column)
    print(f"  {t:<16}{str(c2.value)[:10]:<12}{c2.number_format}")

print("Luật tô màu đọc từ file:")
for cf in ws.conditional_formatting:
    for r in cf.rules:
        ct = ",".join(r.formula) if r.formula else "-"
        print(f"  ưu tiên {r.priority}  {r.type:<11}{str(cf.sqref):<10}{ct}")

# Đếm lại bằng pandas: dòng nào lẽ ra bị tô theo từng luật
bang = pd.read_excel(FILE)
qh = bang["Quá hạn (ngày)"]
print("Đối chiếu số dòng theo luật:")
print(f"  đỏ, quá hạn trên 30 ngày : {(qh > 30).sum()}")
print(f"  vàng, quá hạn 1-30 ngày  : {qh.between(1, 30).sum()}")
print(f"  chữ xanh, đã thu đủ      : {(bang['Trạng thái'] == 'Đã thu đủ').sum()}")
