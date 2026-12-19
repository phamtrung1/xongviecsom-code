"""Ghi bảng lương ra Excel: định dạng tiền, dòng tổng bằng công thức SUM."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

NEN_TIEU_DE = PatternFill("solid", fgColor="24527A")
NEN_TONG = PatternFill("solid", fgColor="DDEBF7")


def ghi_excel(duong_dan, cac_sheet):
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xl:
        for ten, bang in cac_sheet.items():
            bang.to_excel(xl, sheet_name=ten, index=False)
            ws = xl.sheets[ten]
            ws.freeze_panes = "C2"                  # giữ tiêu đề, mã và tên
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = NEN_TIEU_DE
            for i, cot in enumerate(bang.columns, 1):
                chu = get_column_letter(i)
                dai = max([len(str(v)) for v in bang[cot]] + [len(cot)])
                ws.column_dimensions[chu].width = min(dai + 3, 70)
                if bang[cot].dtype == "int64":      # tiền: 1.234.567
                    for o in ws[chu][1:]:
                        o.number_format = "#,##0"
        bl, ws = cac_sheet["Bảng lương"], xl.sheets["Bảng lương"]
        n = len(bl) + 1                             # dòng cuối có dữ liệu
        ws.cell(n + 1, 2, "TỔNG CỘNG").font = Font(bold=True)
        for i, cot in enumerate(bl.columns, 1):
            if bl[cot].dtype == "int64":            # tổng là công thức thật,
                chu = get_column_letter(i)          # sửa số là Excel tự cộng lại
                o = ws.cell(n + 1, i, f"=SUM({chu}2:{chu}{n})")
                o.number_format, o.font = "#,##0", Font(bold=True)
        for o in ws[n + 1]:
            o.fill = NEN_TONG
