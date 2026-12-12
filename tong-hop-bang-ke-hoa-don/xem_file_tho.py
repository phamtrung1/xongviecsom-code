"""Mở file hóa đơn gốc ra xem y nguyên, trước khi viết code xử lý."""
import re
from pathlib import Path

cac_file = sorted(Path("du_lieu").glob("*.xml"))
mau = next(p for p in cac_file if p.read_text(encoding="utf-8").count("<DongHang>") == 2)
print(f"File mẫu: {mau.name}")
for dong in mau.read_text(encoding="utf-8").splitlines():
    print(dong)

print("--- Cả thư mục ---")
noi_dung = [p.read_text(encoding="utf-8") for p in cac_file]
co_00 = sum(1 for t in noi_dung if re.search(r"<ThanhTien>\d+\.00<", t))
print(f"{len(cac_file)} file, {co_00} file ghi tiền kiểu 1250000.00")
for p in cac_file[:3]:
    print("  tên file:", p.name)
