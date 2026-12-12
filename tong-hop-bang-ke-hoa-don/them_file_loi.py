"""Mô phỏng 2 file xấu lẫn vào thư mục: một file tải dở, một file thiếu thẻ."""
from pathlib import Path

THU_MUC = Path("du_lieu")
mau = next(p for p in sorted(THU_MUC.glob("*.xml")) if "(1)" not in p.name)
goc = mau.read_text(encoding="utf-8")

# File 1: tải dở dang, bị cắt cụt giữa chừng
(THU_MUC / "hoadon_tai_do.xml").write_text(goc[: len(goc) // 2], encoding="utf-8")
# File 2: thiếu thẻ ThueSuat ở dòng hàng đầu tiên
(THU_MUC / "hoadon_thieu_the.xml").write_text(
    goc.replace("<ThueSuat>", "<Thue>", 1).replace("</ThueSuat>", "</Thue>", 1),
    encoding="utf-8")
print("Đã thêm 2 file vào du_lieu: hoadon_tai_do.xml, hoadon_thieu_the.xml")
print(f"Lấy nội dung từ {mau.name}")
