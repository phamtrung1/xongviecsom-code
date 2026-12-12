"""Ghi các bảng vào một file Excel và định dạng để nhân sự đọc được ngay."""
import pandas as pd
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

XANH = PatternFill("solid", fgColor="1F6F54")    # nền dòng tiêu đề
CAM = PatternFill("solid", fgColor="F8CBAD")     # có lần quên chấm
VANG = PatternFill("solid", fgColor="FFE699")    # đi muộn nhiều


def to_mau(ws, chu, n, nguong, nen):             # tô ô có giá trị > ngưỡng
    ws.conditional_formatting.add(f"{chu}2:{chu}{n}", CellIsRule(
        operator="greaterThan", formula=[str(nguong)], fill=nen))


def ghi_excel(duong_dan, cac_sheet):
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xl:
        for ten, bang in cac_sheet.items():
            bang.to_excel(xl, sheet_name=ten, index=False)
            ws = xl.sheets[ten]
            ws.freeze_panes = "C2"               # giữ tiêu đề và 2 cột đầu
            ws.auto_filter.ref = ws.dimensions   # nút lọc trên dòng tiêu đề
            ws.row_dimensions[1].height = 32
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = XANH
                o.alignment = Alignment(wrap_text=True, vertical="center")
            for i, cot in enumerate(bang.columns, 1):
                chu = get_column_letter(i)
                dai = max([len(str(v)) for v in bang[cot]] + [9])
                ws.column_dimensions[chu].width = min(dai + 3, 60)
                if bang[cot].dtype == float:     # cột giờ: 2 chữ số lẻ
                    for o in ws[chu][1:]:
                        o.number_format = "0.00"
        bc = cac_sheet["Bảng công"]
        chu = {c: get_column_letter(i) for i, c in enumerate(bc.columns, 1)}
        ws, n = xl.sheets["Bảng công"], len(bc) + 1
        to_mau(ws, chu["Lần quên chấm"], n, 0, CAM)
        to_mau(ws, chu["Phút đi muộn"], n, 60, VANG)
