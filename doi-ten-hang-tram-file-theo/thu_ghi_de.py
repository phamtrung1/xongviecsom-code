"""Vì sao không dùng một vòng lặp đổi tên đơn giản?

Thử nghiệm nhỏ: 2 file khác nhau, danh sách lỡ ghi cùng một tên mới.
"""
import platform
import shutil
from pathlib import Path

thu = Path("thu_nghiem")
shutil.rmtree(thu, ignore_errors=True)
thu.mkdir()
(thu / "Scan_A.pdf").write_text("Hợp đồng ký năm 2024")
(thu / "Scan_B.pdf").write_text("Hợp đồng gia hạn năm 2026")
danh_sach = [("Scan_A.pdf", "NV0150_LeVanAn_HDLD.pdf"),
             ("Scan_B.pdf", "NV0150_LeVanAn_HDLD.pdf")]

print(f"Hệ điều hành: {platform.system()}")
print(f"Trước khi đổi: {len(list(thu.iterdir()))} file")

# Cách 1: vòng lặp đơn giản, gặp tên mới là đổi luôn
for cu, moi in danh_sach:
    try:
        (thu / cu).rename(thu / moi)
        print(f"  Đổi {cu} -> {moi}: không báo lỗi")
    except OSError as loi:
        print(f"  Đổi {cu}: {type(loi).__name__}")
con_lai = sorted(thu.iterdir())
print(f"Sau vòng lặp đơn giản: còn {len(con_lai)} file")
for f in con_lai:
    print(f"  {f.name}: \"{f.read_text()}\"")

# Cách 2: kiểm tra tên mới trước khi đổi, có rồi thì dừng
shutil.rmtree(thu)
thu.mkdir()
(thu / "Scan_A.pdf").write_text("Hợp đồng ký năm 2024")
(thu / "Scan_B.pdf").write_text("Hợp đồng gia hạn năm 2026")
for cu, moi in danh_sach:
    if (thu / moi).exists():
        print(f"Cách an toàn: dừng ở {cu}, vì {moi} đã có")
        break
    (thu / cu).rename(thu / moi)
print(f"Cách an toàn: còn đủ {len(list(thu.iterdir()))} file")
shutil.rmtree(thu)
