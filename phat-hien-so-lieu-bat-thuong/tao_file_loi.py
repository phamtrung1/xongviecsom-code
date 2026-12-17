"""Giả lập lỗi hay gặp: vài ô Số tiền bị gõ tay thành chữ hoặc để trống
trong sổ chi phí tháng 11/2026, lưu thành một file mới."""
from openpyxl import load_workbook

from quy_tac import vnd

wb = load_workbook("du_lieu/so_chi_phi_2025_2026.xlsx")
ws = wb.active
cot = {o.value: o.column for o in ws[1]}
dong_t11 = [r for r in range(2, ws.max_row + 1)
            if ws.cell(r, cot["Số phiếu"]).value.startswith("PC2611")]


def tim(thap, cao):
    """Dòng tháng 11 đầu tiên có số tiền trong khoảng [thap, cao]."""
    return next(r for r in dong_t11
                if thap <= ws.cell(r, cot["Số tiền"]).value <= cao)


chon = [(tim(2_300_000, 2_700_000), "2,5 triệu"),
        (tim(1_100_000, 1_300_000), "1tr2"), (tim(3_000_000, 4_000_000), None)]
for r, gia_tri in sorted(chon):
    o = ws.cell(r, cot["Số tiền"])
    print(f"  dòng {r}: {ws.cell(r, cot['Số phiếu']).value}  "
          f"{vnd(o.value)} -> {gia_tri!r}")
    o.value = gia_tri
wb.save("du_lieu/so_chi_phi_go_tay.xlsx")
print("Đã lưu du_lieu/so_chi_phi_go_tay.xlsx (3 ô Số tiền bị gõ tay)")
