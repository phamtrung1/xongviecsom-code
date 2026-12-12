"""Ghi kết quả đánh dấu và lọc ra một file Excel định dạng sẵn."""
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

XANH = PatternFill("solid", fgColor="1F6F54")    # nền dòng tiêu đề
CAM = PatternFill("solid", fgColor="F8CBAD")     # ô thiếu
VANG = PatternFill("solid", fgColor="FFE699")    # ô có chữ, không phải số


def dinh_dang(ws, bang):
    ws.freeze_panes = "A2"                       # giữ dòng tiêu đề khi cuộn
    ws.auto_filter.ref = ws.dimensions           # nút lọc trên tiêu đề
    for o in ws[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = XANH
        o.alignment = Alignment(wrap_text=True, vertical="center")
    for i, cot in enumerate(bang.columns, 1):
        dai = max([len(str(v)) for v in bang[cot]] + [len(str(cot)), 9])
        ws.column_dimensions[get_column_letter(i)].width = min(dai + 3, 50)


def to_mau(ws, bang, mask, nen):
    """Tô màu các ô có mask đúng. mask cùng thứ tự dòng với bang."""
    for r, (_, dong) in enumerate(mask.iterrows(), 2):
        for cot, co in dong.items():
            if co:
                ws.cell(row=r, column=list(bang.columns).index(cot) + 1
                        ).fill = nen


def ghi_excel(duong_dan, du, can_bo_sung, thieu, sai, tom_tat, ghi_chu):
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xl:
        can_bo_sung.to_excel(xl, sheet_name="Cần bổ sung", index=False)
        du.to_excel(xl, sheet_name="Đủ dữ liệu", index=False)
        tom_tat.to_excel(xl, sheet_name="Tóm tắt", index=False)
        ghi_chu.to_excel(xl, sheet_name="Ghi chú", index=False)
        for ten, bang in [("Cần bổ sung", can_bo_sung),
                          ("Đủ dữ liệu", du), ("Tóm tắt", tom_tat),
                          ("Ghi chú", ghi_chu)]:
            dinh_dang(xl.sheets[ten], bang)
        ws = xl.sheets["Cần bổ sung"]
        to_mau(ws, can_bo_sung, thieu, CAM)
        to_mau(ws, can_bo_sung, sai, VANG)
        for cot in ("Số lượng", "Đơn giá"):      # số có dấu phân cách nghìn
            chu = get_column_letter(list(du.columns).index(cot) + 1)
            for o in xl.sheets["Đủ dữ liệu"][chu][1:]:
                o.number_format = "#,##0"
