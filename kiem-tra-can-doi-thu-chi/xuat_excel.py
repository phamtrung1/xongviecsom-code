"""Ghi các bảng vào một file Excel và định dạng để kế toán đọc được ngay."""
import pandas as pd
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

XANH = PatternFill("solid", fgColor="1F6F54")    # nền dòng tiêu đề
DO = PatternFill("solid", fgColor="F4B6B6")      # tồn quỹ âm
TIEN = {"Tồn đầu ngày", "Thu", "Chi", "Tồn cuối ngày", "Tồn thấp nhất",
        "Quỹ thiếu", "Theo sổ", "Thực đếm", "Chênh lệch"}


def to_do_khi_am(ws, chu, n):                    # tô đỏ ô nhỏ hơn 0
    ws.conditional_formatting.add(f"{chu}2:{chu}{n}", CellIsRule(
        operator="lessThan", formula=["0"], fill=DO))


def ghi_excel(duong_dan, cac_sheet):
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xl:
        for ten, bang in cac_sheet.items():
            bang.to_excel(xl, sheet_name=ten, index=False)
            ws = xl.sheets[ten]
            ws.freeze_panes = "B2"               # giữ tiêu đề và cột đầu
            ws.auto_filter.ref = ws.dimensions   # nút lọc trên dòng tiêu đề
            ws.row_dimensions[1].height = 32
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = XANH
                o.alignment = Alignment(wrap_text=True, vertical="center")
            for i, cot in enumerate(bang.columns, 1):
                chu = get_column_letter(i)
                dai = max([len(str(v)) for v in bang[cot]] + [len(cot), 9])
                ws.column_dimensions[chu].width = min(dai + 3, 60)
                if cot in TIEN:                  # tiền: dấu phân cách nghìn
                    for o in ws[chu][1:]:
                        o.number_format = "#,##0"
        ng, n = cac_sheet["Theo ngày"], len(cac_sheet["Theo ngày"]) + 1
        chu = {c: get_column_letter(i) for i, c in enumerate(ng.columns, 1)}
        to_do_khi_am(xl.sheets["Theo ngày"], chu["Tồn cuối ngày"], n)
        to_do_khi_am(xl.sheets["Theo ngày"], chu["Tồn thấp nhất"], n)
