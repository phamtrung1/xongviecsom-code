"""Ghi kết quả tìm kiếm ra file Excel 3 sheet, có link mở từng file."""
import os
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from doc_file import LOAI

DAM = Font(bold=True, color="FFFFFF")
NEN = PatternFill("solid", fgColor="1E6B52")


def them_sheet(wb, ten, tieu_de, cac_dong, do_rong):
    ws = wb.create_sheet(ten)
    ws.append(tieu_de)
    for dong in cac_dong:
        ws.append(dong)
    for o in ws[1]:                              # dòng tiêu đề nổi bật
        o.font, o.fill = DAM, NEN
    ws.freeze_panes = "A2"                       # cố định dòng tiêu đề
    ws.auto_filter.ref = ws.dimensions           # thêm nút lọc
    for cot, rong in zip("ABCDEFG", do_rong):
        ws.column_dimensions[cot].width = rong
    return ws


def ghi_ket_qua(ten_file, goc, tim_thay, can_xem):
    wb = Workbook()
    wb.remove(wb.active)
    ds = []
    for stt, (f, cho) in enumerate(sorted(tim_thay.items()), start=1):
        vi_tri = ", ".join(v for v, _, _ in cho[:3])
        vi_tri += f" (+{len(cho) - 3})" if len(cho) > 3 else ""
        ds.append([stt, f, LOAI[Path(f).suffix], sum(n for _, n, _ in cho),
                   vi_tri, cho[0][2]])
    ws = them_sheet(wb, "Danh sách file",
                    ["STT", "File", "Loại", "Số chỗ", "Vị trí",
                     "Đoạn trích đầu tiên"], ds, [6, 34, 8, 8, 30, 70])
    thu_muc_xuat = Path(ten_file).resolve().parent
    for hang in ws.iter_rows(min_row=2, min_col=2, max_col=2):
        o = hang[0]                              # link tương đối tới file
        o.hyperlink = os.path.relpath((goc / o.value).resolve(),
                                      thu_muc_xuat)
        o.style = "Hyperlink"
    chi_tiet = [[f, v, n, t] for f, cho in sorted(tim_thay.items())
                for v, n, t in cho]
    them_sheet(wb, "Chi tiết", ["File", "Vị trí", "Số lần", "Đoạn trích"],
               chi_tiet, [34, 16, 8, 70])
    them_sheet(wb, "Cần xem tay", ["File", "Lý do"],
               [list(x) for x in can_xem], [34, 40])
    wb.save(ten_file)
