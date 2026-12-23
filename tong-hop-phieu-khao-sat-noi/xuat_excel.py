"""Ghi các bảng vào một file Excel, định dạng và vẽ biểu đồ cột (openpyxl)."""
import pandas as pd
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

NEN = PatternFill("solid", fgColor="1F6F54")


def dinh_dang(ws):
    for o in ws[1]:                                   # dòng tiêu đề
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = NEN
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for i, cot in enumerate(ws.columns, start=1):     # độ rộng theo nội dung
        rong = max(len(str(o.value or "")) for o in cot)
        ws.column_dimensions[get_column_letter(i)].width = min(rong + 3, 60)


def ve_bieu_do(ws, tieu_de, cot_dau, cot_cuoi, o_dat, ngang=False,
               bo_dong_cuoi=False):
    cuoi = ws.max_row - (1 if bo_dong_cuoi else 0)    # bỏ dòng tổng nếu có
    bd = BarChart()
    bd.type = "bar" if ngang else "col"
    bd.title = tieu_de
    so_lieu = Reference(ws, min_col=cot_dau, max_col=cot_cuoi,
                        min_row=1, max_row=cuoi)      # dòng 1 = tên chuỗi
    nhan = Reference(ws, min_col=1, min_row=2, max_row=cuoi)
    bd.add_data(so_lieu, titles_from_data=True)
    bd.set_categories(nhan)
    if cot_dau == cot_cuoi:
        bd.legend = None                              # một chuỗi: bỏ chú thích
    if ngang:
        bd.x_axis.scaling.orientation = "maxMin"      # dòng đầu nằm trên cùng
    bd.x_axis.delete = False                          # luôn hiện hai trục
    bd.y_axis.delete = False
    bd.width, bd.height = 20, 10
    ws.add_chart(bd, o_dat)


def ghi_bao_cao(ten_file, cac_bang, bieu_do):
    with pd.ExcelWriter(ten_file, engine="openpyxl") as w:
        for ten, bang in cac_bang.items():
            bang.to_excel(w, sheet_name=ten, index=False)
            dinh_dang(w.sheets[ten])
        for ten_sheet, tham_so in bieu_do:
            ve_bieu_do(w.sheets[ten_sheet], **tham_so)
