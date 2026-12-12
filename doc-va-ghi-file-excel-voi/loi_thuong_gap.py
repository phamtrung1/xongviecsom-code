"""Bốn lỗi hay gặp khi đọc, ghi Excel bằng pandas, mỗi lỗi một ví dụ thật."""
import shutil

import openpyxl
import pandas as pd

from doc_quy import doc_quy

# [A] Ô công thức: file do openpyxl tạo chưa từng mở bằng Excel
wb = openpyxl.Workbook()
ws = wb.active
ws.append(["Mặt hàng", "SL", "Đơn giá", "Thành tiền"])
ws.append(["Giấy A4 70gsm", 5, 76000, "=B2*C2"])
ws.append(["Bút bi xanh", 3, 48000, "=B3*C3"])
wb.save("cong_thuc.xlsx")
df = pd.read_excel("cong_thuc.xlsx")
print("[A] Cột công thức đọc bằng pandas:", df["Thành tiền"].tolist())
print("    openpyxl thấy trong ô D2:", openpyxl.load_workbook(
    "cong_thuc.xlsx")["Sheet"]["D2"].value)
df["Thành tiền"] = df["SL"] * df["Đơn giá"]
print("    Tự tính lại bằng pandas:", df["Thành tiền"].tolist())

# [B] Ô gộp (merge): chỉ ô trên cùng bên trái có giá trị
wb = openpyxl.Workbook()
ws = wb.active
ws.append(["Phòng ban", "Mặt hàng", "SL"])
for dong in [["Kế toán", "Giấy A4 70gsm", 4], [None, "Bìa hồ sơ nhựa", 20],
             [None, "Sổ tay A5", 6], ["Kho vận", "Băng keo trong 5cm", 12]]:
    ws.append(dong)
ws.merge_cells("A2:A4")
wb.save("o_gop.xlsx")
df = pd.read_excel("o_gop.xlsx")
print("[B] Ô gộp đọc ra:", df["Phòng ban"].tolist())
df["Phòng ban"] = df["Phòng ban"].ffill()
print("    Sau ffill():  ", df["Phòng ban"].tolist())

# [C] Ghi bằng ExcelWriter mà quên mode="a": cả file bị ghi lại từ đầu
shutil.copy("bao_cao_Q3.xlsx", "ban_sao.xlsx")
print("[C] Trước khi ghi:", len(pd.ExcelFile("ban_sao.xlsx").sheet_names),
      "sheet")
with pd.ExcelWriter("ban_sao.xlsx") as w:
    pd.DataFrame({"Ghi chú": ["Đã duyệt"]}).to_excel(w, sheet_name="Duyệt")
print("    Quên mode='a', sau khi ghi:",
      pd.ExcelFile("ban_sao.xlsx").sheet_names)

# [D] Gõ nhầm ngày không có thật: hàm đọc dừng lại và chỉ đúng dòng Excel
shutil.copy("du_lieu/xuat_kho_Q3_2026.xlsx", "go_nham.xlsx")
wb = openpyxl.load_workbook("go_nham.xlsx")
wb["Tháng 9"]["A12"] = "31/09/2026"
wb.save("go_nham.xlsx")
try:
    doc_quy("go_nham.xlsx")
except ValueError as loi:
    print("[D] Dừng lại:", loi)
