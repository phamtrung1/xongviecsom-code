"""Ghi bảng phân bổ ra file Excel 4 sheet và định dạng bằng openpyxl."""
import numbers

import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

NEN = PatternFill("solid", fgColor="1F6F54")
CAM = PatternFill("solid", fgColor="F8CBAD")


def dinh_dang(ws, co_dinh="B2"):
    for c in ws[1]:                                  # dòng tiêu đề
        c.font, c.fill = Font(bold=True, color="FFFFFF"), NEN
    ws.freeze_panes = co_dinh                        # giữ tiêu đề, cột mã
    ws.auto_filter.ref = ws.dimensions               # nút lọc
    for cot in ws.columns:
        rong = max(len(str(c.value or "")) for c in cot)
        ws.column_dimensions[cot[0].column_letter].width = min(rong + 2, 40)
        for c in cot[1:]:
            if isinstance(c.value, numbers.Number):
                c.number_format = "#,##0"            # 1.250.000


def ghi_excel(file, bang, bp, can_xem, nam):
    ghi_chu = pd.DataFrame({"Ghi chú": [
        f"Bảng phân bổ chi phí trả trước năm {nam}, lập bằng phan_bo.py",
        "Mỗi tháng = số tiền chia số tháng, lấy phần nguyên (đồng)",
        "Phần lẻ còn dư được cộng vào tháng phân bổ cuối cùng",
        "Đầu kỳ = số tiền trừ phần đã PB trước năm, tính lại theo lịch",
        "Phát sinh = số tiền của khoản bắt đầu phân bổ trong năm",
        "Không chia theo số ngày; tháng bắt đầu lấy theo sổ theo dõi",
        "Mã khoản tô cam: có trong sheet Cần kiểm tra"]})
    with pd.ExcelWriter(file, engine="openpyxl") as w:
        bang.to_excel(w, sheet_name="Bảng phân bổ", index=False)
        bp.to_excel(w, sheet_name="Theo bộ phận", index=False)
        can_xem.to_excel(w, sheet_name="Cần kiểm tra", index=False)
        ghi_chu.to_excel(w, sheet_name="Ghi chú", index=False)
        dinh_dang(w.sheets["Bảng phân bổ"], "C2")
        dinh_dang(w.sheets["Theo bộ phận"])
        dinh_dang(w.sheets["Cần kiểm tra"])
        ws = w.sheets["Bảng phân bổ"]
        can = set(can_xem["Mã khoản"])
        for hang in ws.iter_rows(min_row=2):
            if hang[0].value in can:
                hang[0].fill = hang[1].fill = CAM
        bp_ws = w.sheets["Theo bộ phận"]
        for c in bp_ws[bp_ws.max_row]:                # dòng Tổng cộng
            c.font = Font(bold=True)
        ws.column_dimensions[get_column_letter(2)].width = 30
