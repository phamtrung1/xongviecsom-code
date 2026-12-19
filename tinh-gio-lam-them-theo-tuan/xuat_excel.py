"""Ghi các bảng ra một file Excel, tô màu ô sắp chạm và vượt mức trần."""
import pandas as pd
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from cau_hinh import TY_LE_SAP_CHAM

XANH = PatternFill("solid", fgColor="1F4E79")    # nền dòng tiêu đề
DO = PatternFill("solid", fgColor="F4B6B6")      # vượt mức trần
VANG = PatternFill("solid", fgColor="FFE699")    # sắp chạm (từ 80%)


def to_mau(ws, vung, tran, ty_le=TY_LE_SAP_CHAM):
    ws.conditional_formatting.add(vung, CellIsRule(
        operator="greaterThan", formula=[str(tran)], fill=DO))
    ws.conditional_formatting.add(vung, CellIsRule(
        operator="between", formula=[str(round(tran * ty_le, 2)), str(tran)], fill=VANG))


def ghi_excel(duong_dan, cac_sheet, tran_tuan, tran_thang, tran_nam):
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xl:
        for ten, bang in cac_sheet.items():
            bang.to_excel(xl, sheet_name=ten, index=False)
            ws = xl.sheets[ten]
            ws.freeze_panes = "C2"               # giữ tiêu đề và 2 cột đầu
            ws.auto_filter.ref = ws.dimensions
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = XANH
                o.alignment = Alignment(wrap_text=True, vertical="center")
            for i, cot in enumerate(bang.columns, 1):
                dai = max([len(str(v)) for v in bang[cot]] + [len(str(cot))])
                ws.column_dimensions[get_column_letter(i)].width = min(dai + 3, 40)
        cot = {c: get_column_letter(i) for i, c in
               enumerate(cac_sheet["Tổng hợp tháng"].columns, 1)}
        ws, n = xl.sheets["Tổng hợp tháng"], len(cac_sheet["Tổng hợp tháng"]) + 1
        to_mau(ws, f"{cot['Giờ tháng']}2:{cot['Giờ tháng']}{n}", tran_thang)
        to_mau(ws, f"{cot['Giờ năm']}2:{cot['Giờ năm']}{n}", tran_nam)
        tuan = cac_sheet["Theo tuần"]
        ws = xl.sheets["Theo tuần"]
        to_mau(ws, f"C2:{get_column_letter(len(tuan.columns))}{len(tuan) + 1}",
               tran_tuan)
        ws = xl.sheets["Cảnh báo"]                # cả dòng đỏ nếu vượt mức
        n = len(cac_sheet["Cảnh báo"]) + 1
        ws.conditional_formatting.add(f"A2:G{n}", FormulaRule(
            formula=['$G2="Vượt mức"'], fill=DO))
        ws.conditional_formatting.add(f"A2:G{n}", FormulaRule(
            formula=['$G2="Sắp chạm"'], fill=VANG))
