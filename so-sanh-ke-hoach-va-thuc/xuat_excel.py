"""Ghi các bảng ra file Excel: tô màu vượt chi bằng định dạng có điều kiện
và vẽ biểu đồ cột kế hoạch - thực hiện theo phòng ban."""
import pandas as pd
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import quy_dinh as qd

XANH = PatternFill("solid", fgColor="1F6F54")    # nền dòng tiêu đề
CAM = PatternFill("solid", fgColor="F8CBAD")     # vượt nhẹ
DO = PatternFill("solid", fgColor="F4A6A0")      # vượt nhiều
COT_TY_LE = "% thực hiện"
SHEET_PB = "Theo phòng ban"


def to_mau_vuot(ws, bang):
    """Tô cả dòng theo cột % thực hiện. Luật đỏ đặt trước và dừng lại,
    để dòng trên 110% không bị luật cam (trên 100%) tô đè."""
    chu = get_column_letter(list(bang.columns).index(COT_TY_LE) + 1)
    vung = f"A2:{get_column_letter(len(bang.columns))}{len(bang) + 1}"
    ws.conditional_formatting.add(vung, FormulaRule(
        formula=[f"${chu}2>{qd.NGUONG_DO}"], fill=DO, stopIfTrue=True))
    ws.conditional_formatting.add(vung, FormulaRule(
        formula=[f"${chu}2>{qd.NGUONG_CAM}"], fill=CAM))


def ve_bieu_do(ws, n):
    bd = BarChart()
    bd.type = "col"
    bd.title = "Kế hoạch và thực hiện lũy kế theo phòng ban (đồng)"
    bd.add_data(Reference(ws, min_col=2, max_col=3, min_row=1,
                          max_row=n + 1), titles_from_data=True)
    bd.set_categories(Reference(ws, min_col=1, min_row=2, max_row=n + 1))
    bd.x_axis.delete = False
    bd.y_axis.delete = False
    bd.y_axis.number_format = "#,##0"
    bd.width, bd.height = 22, 10
    ws.add_chart(bd, "K2")


def ghi_excel(duong_dan, cac_sheet):
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xl:
        for ten, bang in cac_sheet.items():
            bang.to_excel(xl, sheet_name=ten, index=False)
            ws = xl.sheets[ten]
            ws.freeze_panes = "B2"
            ws.auto_filter.ref = ws.dimensions
            ws.row_dimensions[1].height = 32
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = XANH
                o.alignment = Alignment(wrap_text=True, vertical="center")
            for i, cot in enumerate(bang.columns, 1):
                chu = get_column_letter(i)
                dai = max([len(str(v)) for v in bang[cot]] + [len(cot) // 2,
                                                              12])
                ws.column_dimensions[chu].width = min(dai + 3, 60)
                dinh_dang = ("#,##0" if "(đồng)" in cot else
                             "0.0%" if cot == COT_TY_LE else None)
                if dinh_dang:
                    for o in ws[chu][1:]:
                        o.number_format = dinh_dang
            if COT_TY_LE in bang.columns:
                to_mau_vuot(ws, bang)
        ve_bieu_do(xl.sheets[SHEET_PB], len(cac_sheet[SHEET_PB]))
