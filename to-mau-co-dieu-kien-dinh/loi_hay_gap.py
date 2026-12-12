"""Ba lỗi hay gặp khi định dạng Excel bằng Python, thử trên ô thật."""
from openpyxl import Workbook, load_workbook
from openpyxl.formula.translate import Translator

# Lỗi 1: số lưu dạng chữ thì định dạng số không có tác dụng
wb = Workbook()
ws = wb.active
ws["A1"] = "1.250.000"           # chữ, giống số tiền copy từ web, từ PDF
ws["A2"] = 1250000               # số thật
for o in (ws["A1"], ws["A2"]):
    o.number_format = "#,##0"
print("Lỗi 1: cùng kiểu #,##0 nhưng khác kiểu dữ liệu")
print(f"  A1 {ws['A1'].value!r:<14}loại ô: {ws['A1'].data_type}  (s = chữ)")
print(f"  A2 {ws['A2'].value!r:<14}loại ô: {ws['A2'].data_type}  (n = số)")

# Lỗi 2: định dạng chỉ đổi cách hiển thị, giá trị bên trong giữ nguyên
ws["B2"] = 0.61234
ws["B2"].number_format = "0.0%"
wb.save("thu.xlsx")
b2 = load_workbook("thu.xlsx").active["B2"]
hien = f"{b2.value:.1%}".replace(".", ",")
print("Lỗi 2: tưởng định dạng đã làm tròn số")
print(f"  B2 lưu {b2.value} · kiểu {b2.number_format} · mắt thấy {hien}")

# Lỗi 3: viết công thức luật thiếu dấu đô la, cột bị trượt theo từng ô
goc = "=J2>30"
print("Lỗi 3: công thức luật viết cho ô A2, áp cho cả hàng")
for dich in ("A2", "D2", "K2"):
    moi = Translator(goc, origin="A2").translate_formula(dich)
    print(f"  tại {dich:<3}công thức trượt thành {moi}")
print("  Viết $J2>30 thì cột J được giữ nguyên ở mọi ô")
