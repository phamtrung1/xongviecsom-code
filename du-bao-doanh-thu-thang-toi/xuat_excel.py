"""Ghi nhiều bảng vào một file Excel rồi định dạng bằng openpyxl."""
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def ghi_excel(duong_dan, cac_bang):
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as w:
        for ten, bang in cac_bang.items():
            bang.to_excel(w, sheet_name=ten, index=False)
            ws = w.sheets[ten]
            ws.freeze_panes = "B2"
            ws.auto_filter.ref = ws.dimensions
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = PatternFill("solid", fgColor="1F6F54")
                o.alignment = Alignment(horizontal="center", wrap_text=True)
            for i, cot in enumerate(bang.columns, 1):
                chu = get_column_letter(i)
                rong = max([len(str(cot))] + [len(str(v)) for v in bang[cot]])
                ws.column_dimensions[chu].width = min(rong + 4, 70)
                if pd.api.types.is_numeric_dtype(bang[cot]):
                    dang = "0.0" if "%" in cot else "#,##0"
                    for o in ws[chu][1:]:
                        o.number_format = dang
