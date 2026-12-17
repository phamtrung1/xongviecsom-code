"""Ghi các bảng vào một file Excel, định dạng sẵn để quản lý mở ra là đọc được."""
import pandas as pd
from openpyxl.formatting.rule import CellIsRule, DataBarRule, FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

TIEU_DE = PatternFill("solid", fgColor="2E4A7D")    # nền dòng tiêu đề
XANH = PatternFill("solid", fgColor="C6EFCE")       # điểm KPI từ 100%
DO = PatternFill("solid", fgColor="FFC7CE")         # điểm KPI dưới 70%


def dinh_dang_cot(ws, bang):
    for i, cot in enumerate(bang.columns, 1):
        chu = get_column_letter(i)
        dai = max([len(str(v)) for v in bang[cot]] + [len(cot), 8])
        ws.column_dimensions[chu].width = min(dai + 2, 50)
        dang = None
        if cot.startswith("%") or cot.startswith("Điểm KPI"):
            dang = "0.0%"                             # 0,874 -> 87,4%
        elif "DS" in cot:
            dang = "#,##0"                            # tiền: phân cách nghìn
        if dang:
            for o in ws[chu][1:]:
                o.number_format = dang


def ghi_excel(duong_dan, cac_sheet):
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xl:
        for ten, bang in cac_sheet.items():
            bang.to_excel(xl, sheet_name=ten, index=False)
            ws = xl.sheets[ten]
            ws.freeze_panes = "A2"                    # giữ dòng tiêu đề
            ws.auto_filter.ref = ws.dimensions
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = TIEU_DE
                o.alignment = Alignment(wrap_text=True, vertical="center")
            dinh_dang_cot(ws, bang)
            ws.page_setup.orientation = "landscape"   # in vừa 1 trang ngang
            ws.page_setup.fitToWidth = 1
            ws.page_setup.fitToHeight = 0
            ws.sheet_properties.pageSetUpPr.fitToPage = True
        b = cac_sheet["Bảng KPI"]
        chu = {c: get_column_letter(i) for i, c in enumerate(b.columns, 1)}
        ws, n = xl.sheets["Bảng KPI"], len(b) + 1
        vung = f"{chu['Điểm KPI']}2:{chu['Điểm KPI']}{n}"
        ws.conditional_formatting.add(vung, CellIsRule(
            operator="greaterThanOrEqual", formula=["1"], fill=XANH))
        o = f"{chu['Điểm KPI']}2"                    # ô trống không tô đỏ
        ws.conditional_formatting.add(vung, FormulaRule(
            formula=[f"AND(ISNUMBER({o}),{o}<0.7)"], fill=DO))
        ws.conditional_formatting.add(
            f"{chu['% DS']}2:{chu['% DS']}{n}",
            DataBarRule(start_type="num", start_value=0, end_type="num",
                        end_value=1.2, color="5B9BD5"))
