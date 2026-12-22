"""Ghi các bảng vào một file Excel và định dạng để kế toán đọc được ngay."""
import pandas as pd
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

XANH = PatternFill("solid", fgColor="1F6F54")    # nền dòng tiêu đề
CAM = PatternFill("solid", fgColor="F8CBAD")     # còn khoản chờ xác nhận
VANG = PatternFill("solid", fgColor="FFE699")    # phải thu hồi tạm ứng
TIEN = ("Phụ cấp", "Chi phí", "Tổng", "Tạm ứng", "Chi thêm", "Thu hồi",
        "Chờ", "Số tiền")                        # cột đầu tên là số tiền


def to_mau(ws, chu, n, nen):                     # tô ô có giá trị lớn hơn 0
    ws.conditional_formatting.add(f"{chu}2:{chu}{n}", CellIsRule(
        operator="greaterThan", formula=["0"], fill=nen))


def ghi_excel(duong_dan, cac_sheet):
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xl:
        for ten, bang in cac_sheet.items():
            bang.to_excel(xl, sheet_name=ten, index=False)
            ws = xl.sheets[ten]
            ws.freeze_panes = "A2"               # giữ dòng tiêu đề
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
                if cot.startswith(TIEN):
                    for o in ws[chu][1:]:        # tiền: 1.250.000
                        o.number_format = "#,##0"
        bt = cac_sheet["Bảng thanh toán"]
        chu = {c: get_column_letter(i) for i, c in enumerate(bt.columns, 1)}
        ws, n = xl.sheets["Bảng thanh toán"], len(bt) + 1
        to_mau(ws, chu["Chờ xác nhận"], n, CAM)
        to_mau(ws, chu["Thu hồi tạm ứng"], n, VANG)
