"""Ghi cầu nối vào sheet Excel kèm biểu đồ cột chồng (cách làm thác nước cổ điển).

Ý tưởng: mỗi bước là một cột chồng gồm phần 'nền' vô hình đỡ bên dưới và phần
màu (tăng, giảm hoặc tổng) nằm trên nền.
"""
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.legend import LegendEntry
from openpyxl.styles import Font, PatternFill

from cau_noi import khoang_truc

CAC_COT = ["Bước", "Thay đổi (đồng)", "Mức sau bước (đồng)", "Nền",
           "Tăng", "Giảm", "Tổng"]


def ghi_sheet(wb, ten_sheet, buoc, nhan_tong, tieu_de):
    ws = wb.create_sheet(ten_sheet)
    ws.append(CAC_COT)
    for b in buoc:
        tu, den = b["tu"] / 1e6, b["den"] / 1e6
        nen = 0 if b["loai"] == "tong" else min(tu, den)
        tang = abs(den - tu) if b["loai"] == "tang" else 0
        giam = abs(den - tu) if b["loai"] == "giam" else 0
        tong = den if b["loai"] == "tong" else 0
        ten = nhan_tong[b["nhan"]] if b["loai"] == "tong" else b["nhan"]
        ws.append([ten, b["gia_tri"], b["den"], round(nen, 1), round(tang, 1),
                   round(giam, 1), round(tong, 1)])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="2B5C4A")
    ws.freeze_panes = "A2"
    for hang in ws.iter_rows(min_row=2, min_col=2, max_col=3):
        for c in hang:
            c.number_format = "#,##0;-#,##0"
    for cot, rong in zip("ABCDEFG", (26, 18, 20, 9, 9, 9, 9)):
        ws.column_dimensions[cot].width = rong

    bd = BarChart()
    bd.type, bd.grouping, bd.overlap = "col", "stacked", 100
    bd.title = tieu_de + " (triệu đồng)"
    n = len(buoc)
    bd.add_data(Reference(ws, min_col=4, max_col=7, min_row=1, max_row=n + 1),
                titles_from_data=True)
    bd.set_categories(Reference(ws, min_col=1, min_row=2, max_row=n + 1))
    nen, tang, giam, tong = bd.series
    nen.graphicalProperties.noFill = True              # phần nền vô hình
    nen.graphicalProperties.line.noFill = True
    for s, mau in ((tang, "0CA30C"), (giam, "D03B3B"), (tong, "4A4A47")):
        s.graphicalProperties.solidFill = mau
        s.dLbls = DataLabelList()
        s.dLbls.showVal = True
        for k in ("showSerName", "showCatName", "showLegendKey", "showPercent"):
            setattr(s.dLbls, k, False)
        s.dLbls.numFmt = "#,##0.0;-#,##0.0;;"           # ẩn nhãn số 0
    bd.legend.legendEntry = [LegendEntry(idx=0, delete=True)]
    bd.legend.position = "b"
    duoi, tren = khoang_truc(buoc)
    bd.y_axis.scaling.min, bd.y_axis.scaling.max = duoi, tren
    bd.x_axis.delete = bd.y_axis.delete = False
    bd.height, bd.width, bd.gapWidth = 11, 24, 60
    ws.add_chart(bd, "I2")
    return ws
