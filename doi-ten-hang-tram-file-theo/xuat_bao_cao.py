"""Ghi báo cáo đổi tên ra Excel: mỗi dòng danh sách một dòng kết quả."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

XANH = PatternFill("solid", fgColor="DDF0E4")
CAM = PatternFill("solid", fgColor="FBE3CF")
DAM = PatternFill("solid", fgColor="1E6B52")


def ghi_bao_cao(duong_dan, ke_hoach, ngoai_ds, trang_thai_ok):
    wb = Workbook()
    ws = wb.active
    ws.title = "Kết quả"
    ws.append(["Dòng Excel", "Tên file gốc", "Tên file mới", "Trạng thái",
               "Ghi chú"])
    for k in ke_hoach:
        ws.append([k["dong"], k["goc"], k["moi"] or "",
                   "Bỏ qua" if k["loi"] else trang_thai_ok, k["loi"] or ""])
        ws.cell(ws.max_row, 4).fill = CAM if k["loi"] else XANH
    ws2 = wb.create_sheet("Ngoài danh sách")
    ws2.append(["Tên file (giữ nguyên, không đổi)"])
    for ten in ngoai_ds:
        ws2.append([ten])
    for trang in (ws, ws2):
        for o in trang[1]:
            o.font = Font(bold=True, color="FFFFFF")
            o.fill = DAM
        trang.freeze_panes = "A2"
        trang.auto_filter.ref = trang.dimensions
        for cot in trang.columns:
            rong = max(len(str(o.value or "")) for o in cot)
            trang.column_dimensions[cot[0].column_letter].width = rong + 3
    wb.save(duong_dan)
