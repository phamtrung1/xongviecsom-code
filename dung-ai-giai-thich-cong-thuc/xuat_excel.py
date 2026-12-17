"""Tạo file Excel để tự kiểm tra công thức mới ngay trong Excel.

Sheet "Kiểm tra": dữ liệu + ca biên, cột H là công thức gốc (Excel tự tính
khi mở file), cột I là kết quả Python tính sẵn, cột J để trống cho bạn dán
công thức mới, cột K so J với H. Sheet "Tóm tắt" đếm số dòng khớp/lệch.
openpyxl chỉ GHI công thức, không tính: con số do Excel tính khi mở file.
"""
import re

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

import excel_mini as em
from bang import doc_bang, tao_ca_bien
from cong_thuc import COT, DA_SUA, GOC

cay_goc = em.doc(GOC)
dong_list = doc_bang() + tao_ca_bien()

wb = Workbook()
ws = wb.active
ws.title = "Kiểm tra"
tieu_de = list(COT.values()) + ["Thưởng (công thức gốc)", "Python tính",
                                 "Dán công thức mới vào đây", "Khớp gốc?"]
ws.append(tieu_de)
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="1F6F5C")

for r, d in enumerate(dong_list, start=2):
    for j, chu in enumerate("ABCDEFG", start=1):
        ws.cell(r, j, d[chu])
    # cùng công thức gốc, chỉ đổi ô dòng 2 (A2, D2...) thành dòng r
    ws.cell(r, 8, re.sub(r"\b([A-G])2\b", rf"\g<1>{r}", GOC))
    kq, _ = em.tinh(cay_goc, d)
    ws.cell(r, 9, kq)
    ws.cell(r, 11, f'=IF(J{r}="","",J{r}=H{r})')
    for j in (4, 5, 8, 9):
        ws.cell(r, j).number_format = "#,##0"
ws.freeze_panes = "C2"
ws.auto_filter.ref = ws.dimensions
for chu, rong in zip("ABCDEFGHIJK", [9, 22, 13, 16, 16, 10, 10, 18, 14, 22, 11]):
    ws.column_dimensions[chu].width = rong

cuoi = len(dong_list) + 1
tt = wb.create_sheet("Tóm tắt")
tt.append(["Chỉ số", "Giá trị (Excel tự tính)"])
tt.append(["Số dòng lệch với công thức gốc", f"=COUNTIF('Kiểm tra'!K2:K{cuoi},FALSE)"])
tt.append(["Số dòng khớp với công thức gốc", f"=COUNTIF('Kiểm tra'!K2:K{cuoi},TRUE)"])
tt.append(["Excel và Python tính khác nhau",
           f"=SUMPRODUCT(--('Kiểm tra'!H2:H{cuoi}<>'Kiểm tra'!I2:I{cuoi}))"])
tt.column_dimensions["A"].width = 34
tt.column_dimensions["B"].width = 26

gc = wb.create_sheet("Ghi chú")
gc.append(["Công thức gốc (ô H2)", GOC])
gc.append(["Bản viết lại đã kiểm tra", DA_SUA])
gc.append(["Lưu ý", "Dữ liệu giả lập. Dán công thức mới vào J2 rồi kéo xuống."])
gc.column_dimensions["A"].width = 26
gc.column_dimensions["B"].width = 100
wb.save("kiem_tra_cong_thuc.xlsx")

# Mở lại file để chắc mọi thứ đã được ghi đúng chỗ
wb2 = load_workbook("kiem_tra_cong_thuc.xlsx")
k = wb2["Kiểm tra"]
print("Đã tạo kiem_tra_cong_thuc.xlsx, các sheet:", ", ".join(wb2.sheetnames))
print(f"Sheet Kiểm tra: {k.max_row - 1} dòng ({len(doc_bang())} dòng bảng thưởng"
      f" + {len(tao_ca_bien())} ca biên)")
print("H3 chứa:", k["H3"].value[:60] + "...")
print("K3 chứa:", k["K3"].value)
print("Tóm tắt B2:", wb2["Tóm tắt"]["B2"].value)
print("Lưu ý: openpyxl không tính công thức; Excel tính khi bạn mở file.")
