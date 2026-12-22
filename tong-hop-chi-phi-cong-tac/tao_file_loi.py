"""Giả lập sự cố hay gặp: có người xóa dòng "Đến ngày" khi chỉnh phiếu,
nên phiếu không còn đúng mẫu. Tạo thư mục phieu_loi/ gồm 3 phiếu, trong đó
phiếu thứ hai bị mất dòng đó."""
from pathlib import Path

from openpyxl import load_workbook

nguon = sorted(p for p in Path("phieu").glob("*.xlsx")
               if not p.name.startswith("~$"))[:3]
Path("phieu_loi").mkdir(exist_ok=True)
for i, p in enumerate(nguon):
    wb = load_workbook(p)
    ws = wb.active
    if i == 1:
        for hang in ws.iter_rows(min_col=1, max_col=2):
            if hang[0].value == "Đến ngày":
                hang[0].value = None             # xóa nhãn, giữ lại giá trị
    wb.save(Path("phieu_loi") / p.name)
print(f"Đã tạo thư mục phieu_loi/ ({len(nguon)} phiếu)")
print(f"Phiếu bị sửa: {nguon[1].name}, mất nhãn \"Đến ngày\"")
