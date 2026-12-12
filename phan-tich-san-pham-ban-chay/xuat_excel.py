"""Ghi nhiều bảng ra một file Excel và định dạng bằng openpyxl."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

MAU_NHOM = {"A": "C6EFCE", "B": "FFEB9C", "C": "F8CBAD", "Không bán": "D9D9D9"}
DANG_SO = {"Doanh thu": "#,##0", "Giá trị tồn": "#,##0", "% doanh thu": "0.0%",
           "% lũy kế": "0.0%", "% số mã": "0.0%", "% giá trị tồn": "0.0%",
           "Số tháng tồn": "0.0"}


def ghi_excel(ten_file, cac_sheet):
    with pd.ExcelWriter(ten_file, engine="openpyxl") as ghi:
        for ten, bang in cac_sheet.items():
            bang.to_excel(ghi, sheet_name=ten, index=False)
            ws = ghi.sheets[ten]
            ws.freeze_panes = "C2"                 # giữ dòng tiêu đề, 2 cột đầu
            ws.auto_filter.ref = ws.dimensions     # nút lọc trên tiêu đề
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = PatternFill("solid", fgColor="1F6F54")
            for i, cot in enumerate(bang.columns, start=1):
                rong = max([len(str(cot))] +
                           [len(str(v)) for v in bang[cot].head(200)])
                ws.column_dimensions[get_column_letter(i)].width = min(rong + 2, 45)
                for o in ws.iter_cols(min_col=i, max_col=i, min_row=2):
                    for x in o:
                        if cot in DANG_SO:
                            x.number_format = DANG_SO[cot]
                        if cot == "Nhóm ABC" and x.value in MAU_NHOM:
                            x.fill = PatternFill("solid", fgColor=MAU_NHOM[x.value])
