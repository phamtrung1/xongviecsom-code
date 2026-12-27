"""Lỗi hay gặp: file có công thức nhưng CHƯA được Excel tính và lưu lại.

openpyxl ghi công thức dạng chữ, không tự tính. pandas chỉ đọc giá trị đã
tính được lưu trong file, nên cột công thức bị đọc thành ô trống."""
import openpyxl
import pandas as pd

wb = openpyxl.Workbook()
ws = wb.active
ws.append(["Mã hàng", "Số lượng", "Đơn giá", "Thành tiền"])
ws.append(["SP01", 10, 68000, "=B2*C2"])
ws.append(["SP05", 4, 12000, "=B3*C3"])
wb.save("chua_tinh.xlsx")

print("pandas.read_excel (chỉ đọc giá trị đã tính):")
print(pd.read_excel("chua_tinh.xlsx").to_string(index=False))
o = openpyxl.load_workbook("chua_tinh.xlsx")["Sheet"]["D2"]
print(f"openpyxl đọc ô D2 : {o.value!r}  (chỉ là chữ công thức)")
o = openpyxl.load_workbook("chua_tinh.xlsx", data_only=True)["Sheet"]["D2"]
print(f"openpyxl data_only: {o.value!r}  (chưa có giá trị đã tính)")
print("=> Mở file bằng Excel, bấm lưu một lần rồi mới đọc bằng pandas.")
