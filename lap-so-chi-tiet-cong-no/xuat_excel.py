"""Ghi sổ chi tiết công nợ ra file Excel bằng openpyxl."""
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import quy_dinh as q

XANH = PatternFill("solid", fgColor="1F6F54")
CAM = PatternFill("solid", fgColor="F8CBAD")
TIEN = "#,##0"


def dinh_dang_dau(ws, hang, rong):
    for c, do_rong in enumerate(rong, 1):
        o = ws.cell(hang, c)
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = XANH
        o.alignment = Alignment(horizontal="center", vertical="center",
                                wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = do_rong
    ws.freeze_panes = ws.cell(hang + 1, 3)
    ws.auto_filter.ref = f"A{hang}:{get_column_letter(len(rong))}{hang}"


def kieu_python(v):
    """Đổi kiểu của pandas/numpy sang kiểu Python thường để openpyxl ghi."""
    if hasattr(v, "to_pydatetime"):
        return v.to_pydatetime()
    return v.item() if hasattr(v, "item") else v


def ghi_bang(ws, bang, hang_dau, rong):
    """Ghi DataFrame bắt đầu từ hàng hang_dau, cột tiền có dấu phân cách."""
    for c, ten in enumerate(bang.columns, 1):
        ws.cell(hang_dau, c, ten)
    for r, dong in enumerate(bang.itertuples(index=False), hang_dau + 1):
        for c, v in enumerate(dong, 1):
            o = ws.cell(r, c, kieu_python(v))
            ten = bang.columns[c - 1]
            if ten == "Ngày":
                o.number_format = "dd/mm/yyyy"
            elif ten.startswith(("Dư", "Phát sinh")) or ten == "Số tiền":
                o.number_format = TIEN
    dinh_dang_dau(ws, hang_dau, rong)


def ghi_excel(duong_dan, tong_hop, so_ct, cac_so, can_kiem, ghi_chu):
    wb = Workbook()
    ws = wb.active
    ws.title = "Tổng hợp"
    ghi_bang(ws, tong_hop, 1, [10, 34, 16, 16, 16, 16, 16, 16, 10])
    cuoi = len(tong_hop) + 1
    ws.conditional_formatting.add(f"H2:H{cuoi}",
                                  CellIsRule(operator="greaterThan",
                                             formula=["0"], fill=CAM))
    # Sổ chi tiết từng khách: mỗi khách một sheet
    for ma, so in cac_so.items():
        sh = wb.create_sheet(ma)
        ten = so_ct.loc[ma, "Tên khách hàng"]
        sh["A1"] = f"SỔ CHI TIẾT CÔNG NỢ PHẢI THU (TK {q.TAI_KHOAN})"
        sh["A1"].font = Font(bold=True, size=14)
        sh["A2"] = f"Khách hàng: {ma} - {ten}"
        sh["A3"] = f"Kỳ: {q.KY_TU} đến {q.KY_DEN}  ·  Đơn vị: đồng"
        ghi_bang(sh, so, 5, [12, 14, 34, 16, 16, 16, 16])
    sh = wb.create_sheet("Cần kiểm tra")
    ghi_bang(sh, can_kiem, 1, [12, 14, 10, 20, 30, 16, 34])
    sh = wb.create_sheet("Ghi chú")
    for dong in ghi_chu:
        sh.append([dong])
    sh.column_dimensions["A"].width = 100
    wb.save(duong_dan)
