"""Đọc nhan_vien.xlsx, thêm 4 cột Họ, Tên đệm, Tên, Ghi chú, lưu thành file mới."""
from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter

from tach_ten import lam_sach, tach_ho_ten

wb = load_workbook("nhan_vien.xlsx")
ws = wb["Nhân sự"]
tieu_de = [o.value for o in ws[1]]
cot_ten = tieu_de.index("Họ và tên")            # tìm cột theo tên, không theo vị trí
cot_dau = len(tieu_de) + 1                      # 4 cột mới nằm cuối bảng
for i, ten in enumerate(["Họ", "Tên đệm", "Tên", "Ghi chú"]):
    ws.cell(1, cot_dau + i, ten)
    ws.column_dimensions[get_column_letter(cot_dau + i)].width = 16
vang = PatternFill("solid", fgColor="FFF2CC")   # tô vàng dòng cần xem lại

can_xem, da_sua = [], 0
for dong in ws.iter_rows(min_row=2):
    ma, goc = dong[0].value, dong[cot_ten].value
    ho, dem, ten, ghi_chu = tach_ho_ten(goc)
    da_sua += bool(ghi_chu == "" and lam_sach(goc) != goc)
    for i, v in enumerate((ho, dem, ten, ghi_chu)):
        o = ws.cell(dong[0].row, cot_dau + i, v)
        if ghi_chu:
            o.fill = vang
    if ghi_chu:
        can_xem.append(f"{ma}: {ghi_chu} ({goc!r})")
wb.save("nhan_vien_da_tach.xlsx")                # file gốc giữ nguyên

tong = ws.max_row - 1
print(f"Đọc {tong} dòng từ nhan_vien.xlsx")
print(f"Tách được {tong - len(can_xem)} dòng, trong đó {da_sua} dòng phải làm sạch trước")
print(f"Cần xem lại {len(can_xem)} dòng:")
for d in can_xem:
    print("  ", d)
print("Đã lưu nhan_vien_da_tach.xlsx")
