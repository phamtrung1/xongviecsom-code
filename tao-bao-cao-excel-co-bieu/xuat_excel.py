"""Ghi các bảng của một tháng ra file Excel và gắn biểu đồ Excel thật.
Vùng dữ liệu của biểu đồ tính theo số dòng thật của tháng đó."""
from datetime import datetime

import pandas as pd
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Font, PatternFill

XANH, XAM = "1F6F54", "BFBFBF"


def dinh_dang(ws):
    for o in ws[1]:                                  # dòng tiêu đề
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor=XANH)
    for hang in ws.iter_rows(min_row=2):
        for o in hang:
            if isinstance(o.value, datetime):
                o.number_format = "dd/mm/yyyy"
            elif isinstance(o.value, (int, float)):  # số nguyên: không số lẻ
                o.number_format = ("#,##0" if float(o.value).is_integer()
                                   else "#,##0.0")
    for cot in ws.columns:                           # độ rộng theo nội dung
        dai = max(len(str(o.value or "")) for o in cot)
        ws.column_dimensions[cot[0].column_letter].width = min(dai + 3, 34)
    ws.freeze_panes = "B2"


def gan_bieu_do(ws, loai, cot_dau, cot_cuoi, tieu_de):
    n = ws.max_row                                   # dòng cuối THẬT tháng này
    bd = LineChart() if loai == "duong" else BarChart()
    if loai == "ngang":                              # cột ngang, cao nhất ở trên
        bd.type, bd.legend = "bar", None
        bd.x_axis.scaling.orientation = "maxMin"
        bd.dataLabels = DataLabelList(showVal=True)
    bd.add_data(Reference(ws, min_col=cot_dau, max_col=cot_cuoi,
                          min_row=1, max_row=n), titles_from_data=True)
    bd.set_categories(Reference(ws, min_col=1, min_row=2, max_row=n))
    bd.title, bd.y_axis.title = tieu_de, "triệu đồng"
    bd.y_axis.scaling.min = 0                        # trục giá trị từ 0
    bd.y_axis.number_format = "#,##0"
    bd.x_axis.delete = bd.y_axis.delete = False
    bd.width, bd.height = 18, 9                      # cm
    mau = [XAM, XANH] if len(bd.series) == 2 else [XANH]
    for s, m in zip(bd.series, mau):                 # tháng trước xám, nay xanh
        s.graphicalProperties.solidFill = m
        s.graphicalProperties.line.solidFill = m
    ws.add_chart(bd, "H2")


def ghi_bao_cao(duong_dan, cac_sheet):
    so_bieu_do = 0
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xw:
        for ten, (bang, bieu_do) in cac_sheet.items():
            bang.to_excel(xw, sheet_name=ten, index=False)
            ws = xw.sheets[ten]
            dinh_dang(ws)
            if bieu_do:
                gan_bieu_do(ws, *bieu_do)
                so_bieu_do += 1
    return so_bieu_do
