"""Định dạng file công nợ: tiêu đề, cố định dòng, số, ngày, tô màu có điều kiện."""
import sys
import textwrap

from openpyxl import load_workbook
from openpyxl.formatting.rule import CellIsRule, DataBarRule, FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

VAO = sys.argv[1] if len(sys.argv) > 1 else "cong_no_T11_2026.xlsx"
RA = "bao_cao_cong_no.xlsx"
CAN = ["Mã HĐ", "Ngày lập", "Khách hàng", "Hạn thanh toán", "Số tiền",
       "Đã thu", "Còn nợ", "Tỷ lệ đã thu", "Quá hạn (ngày)", "Trạng thái"]
KIEU_SO = {"Ngày lập": "dd/mm/yyyy", "Hạn thanh toán": "dd/mm/yyyy",
           "Số tiền": "#,##0", "Đã thu": "#,##0", "Còn nợ": "#,##0",
           "Tỷ lệ đã thu": "0.0%", "Quá hạn (ngày)": "0"}
HET = 1000                       # luật áp tới dòng 1000, thêm dòng mới vẫn tô

wb = load_workbook(VAO)
ws = wb.active
tieu_de = [o.value for o in ws[1]]
thieu = [c for c in CAN if c not in tieu_de]
if thieu:
    print(f"DỪNG: {VAO} thiếu cột {', '.join(thieu)}")
    print("Cột đang có:")
    print(textwrap.fill(", ".join(map(str, tieu_de)), 76,
                        initial_indent="  ", subsequent_indent="  "))
    sys.exit(1)
cot = {t: get_column_letter(i) for i, t in enumerate(tieu_de, 1)}
n = ws.max_row

# 1) Dòng tiêu đề: đậm, nền xanh, cố định khi cuộn, có nút lọc
for o in ws[1]:
    o.font = Font(bold=True, color="FFFFFF")
    o.fill = PatternFill("solid", fgColor="1F4E79")
    o.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws.row_dimensions[1].height = 32
ws.freeze_panes = "D2"           # giữ dòng 1 và 3 cột đầu
ws.auto_filter.ref = ws.dimensions

# 2) Định dạng số, ngày, phần trăm (chỉ đổi cách hiển thị, giá trị giữ nguyên)
for ten, kieu in KIEU_SO.items():
    for o in ws[cot[ten]][1:]:
        o.number_format = kieu

# 3) Tô màu có điều kiện (luật nào thêm trước thì ưu tiên trước)
qh = cot["Quá hạn (ngày)"]
DO = PatternFill(bgColor="F4B6B6")
VANG = PatternFill(bgColor="FFE699")
ws.conditional_formatting.add(
    f"A2:{get_column_letter(ws.max_column)}{HET}",
    FormulaRule(formula=[f"${qh}2>30"], fill=DO))
ws.conditional_formatting.add(
    f"{qh}2:{qh}{HET}",
    CellIsRule(operator="between", formula=["1", "30"], fill=VANG))
ws.conditional_formatting.add(
    f"{cot['Trạng thái']}2:{cot['Trạng thái']}{HET}",
    CellIsRule(operator="equal", formula=['"Đã thu đủ"'],
               font=Font(bold=True, color="1E7B34")))
ws.conditional_formatting.add(
    f"{cot['Còn nợ']}2:{cot['Còn nợ']}{HET}",
    DataBarRule(start_type="num", start_value=0, end_type="max", color="5B9BD5"))

# 4) Độ rộng cột và trang in
for t, rong in {"Mã HĐ": 10, "Khách hàng": 26, "Tỉnh/thành": 17}.items():
    if t in cot:
        ws.column_dimensions[cot[t]].width = rong
for t in ("Ngày lập", "Hạn thanh toán", "Số tiền", "Đã thu", "Còn nợ"):
    ws.column_dimensions[cot[t]].width = 15
ws.print_title_rows = "1:1"      # dòng tiêu đề lặp lại ở mọi trang in
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)

wb.save(RA)
print(f"Đọc {VAO}: {n - 1} dòng dữ liệu, {len(tieu_de)} cột")
print(f"Cố định {ws.freeze_panes}, nút lọc {ws.auto_filter.ref}")
print(f"Đã thêm {sum(len(c.rules) for c in ws.conditional_formatting)} luật tô màu")
print(f"Đã ghi {RA} (file gốc không bị sửa)")
