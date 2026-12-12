"""Ghi các bảng vào một file Excel và định dạng cho dễ đọc."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

XANH = PatternFill("solid", fgColor="1F6F54")    # nền dòng tiêu đề
CAM = PatternFill("solid", fgColor="F8CBAD")     # dòng không tìm thấy mã


def ghi_excel(duong_dan, cac_sheet, cot_tien=("Đơn giá", "Thành tiền")):
    with pd.ExcelWriter(duong_dan, engine="openpyxl",
                        datetime_format="DD/MM/YYYY") as xl:
        for ten, bang in cac_sheet.items():
            bang.to_excel(xl, sheet_name=ten, index=False)
            ws = xl.sheets[ten]
            ws.freeze_panes = "A2"               # giữ dòng tiêu đề khi cuộn
            ws.auto_filter.ref = ws.dimensions   # nút lọc
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = XANH
            for i, cot in enumerate(bang.columns, 1):
                chu = get_column_letter(i)
                dai = max([len(str(v)) for v in bang[cot]] + [len(cot), 8])
                ws.column_dimensions[chu].width = min(dai + 3, 50)
                if cot in cot_tien:
                    for o in ws[chu][1:]:
                        o.number_format = "#,##0"
            if "Tình trạng" in bang.columns:     # tô cam dòng chưa ghép được
                for r, tt in enumerate(bang["Tình trạng"], 2):
                    if tt != "Đã ghép":
                        for o in ws[r]:
                            o.fill = CAM
