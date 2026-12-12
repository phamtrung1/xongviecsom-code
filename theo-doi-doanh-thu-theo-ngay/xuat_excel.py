"""Ghi nhiều bảng ra một file Excel và định dạng sẵn."""
import pandas as pd
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

XANH = PatternFill("solid", fgColor="1F6F54")


def ghi_excel(ten_file, cac_sheet):
    with pd.ExcelWriter(ten_file, engine="openpyxl") as w:
        for ten, bang in cac_sheet.items():
            bang.to_excel(w, sheet_name=ten, index=False)
            ws = w.sheets[ten]
            ws.freeze_panes = "B2"
            ws.auto_filter.ref = ws.dimensions
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = XANH
                o.alignment = Alignment(wrap_text=True, vertical="center")
            for i, cot in enumerate(bang.columns, 1):
                chu = get_column_letter(i)
                dai = max([len(str(cot))] + [len(str(v)) for v in bang[cot].head(200)])
                ws.column_dimensions[chu].width = min(dai + 3, 60)
                kieu = None
                if cot.startswith("So với"):
                    kieu = "+0.0%;-0.0%;0.0%"
                    ws.conditional_formatting.add(
                        f"{chu}2:{chu}{len(bang) + 1}",
                        CellIsRule(operator="lessThan", formula=["0"],
                                   font=Font(color="C00000")))
                elif cot.startswith("Doanh thu") or cot.startswith("TB"):
                    kieu = "#,##0"
                if kieu:
                    for o in ws[chu][1:]:
                        o.number_format = kieu
