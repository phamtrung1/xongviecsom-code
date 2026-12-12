"""Xuất báo cáo phép năm ra Excel có định dạng, dùng openpyxl."""
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from quy_dinh import NAM, NGAY_CHOT, NHAC_CON_NHIEU

DAU = PatternFill("solid", fgColor="1F4E78")
DO = PatternFill("solid", fgColor="F8CBAD")
VANG = PatternFill("solid", fgColor="FFE699")


def ghi_sheet(ws, bang, rong):
    ws.append(list(bang.columns))
    for dong in bang.itertuples(index=False):
        ws.append([v.to_pydatetime() if hasattr(v, "to_pydatetime") else v
                   for v in dong])
    for o in ws[1]:
        o.font, o.fill = Font(bold=True, color="FFFFFF"), DAU
        o.alignment = Alignment(wrap_text=True, vertical="center")
    for i, w in enumerate(rong, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def xuat_bao_cao(bang, buoi, kiem_tra, ten_file):
    wb = Workbook()
    ws = wb.active
    ws.title = "Tổng hợp"
    ghi_sheet(ws, bang, [9, 22, 12, 13, 10, 11, 9, 12, 9])
    n = ws.max_row
    for r in range(2, n + 1):
        ws[f"D{r}"].number_format = "dd/mm/yyyy"
        ws[f"I{r}"] = f"=F{r}-G{r}-H{r}"            # Còn lại = công thức
        for c in "GHI":
            ws[f"{c}{r}"].number_format = "0.0"
    ws.conditional_formatting.add(
        f"I2:I{n}", CellIsRule(operator="lessThan", formula=["0"], fill=DO))
    ws.conditional_formatting.add(
        f"I2:I{n}", CellIsRule(operator="greaterThanOrEqual",
                               formula=[str(NHAC_CON_NHIEU)], fill=VANG))
    ws[f"A{n + 2}"] = (f"Phép năm {NAM}, số liệu chốt {NGAY_CHOT:%d/%m/%Y}. "
                       "Quy định mẫu, dữ liệu giả định.")

    ct = wb.create_sheet("Chi tiết buổi nghỉ")
    ghi_sheet(ct, buoi.drop(columns="Đã nghỉ"), [10, 9, 12, 8, 9])
    for r in range(2, ct.max_row + 1):
        ct[f"C{r}"].number_format = "dd/mm/yyyy"

    kt = wb.create_sheet("Cần kiểm tra")
    ghi_sheet(kt, kiem_tra, [10, 9, 34])
    wb.save(ten_file)
