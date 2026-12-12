"""Thử hàm đọc số với những giá trị "lạ" hay gặp trong file Excel thật."""
from doc_so import doc_so_tien

print(f"{'5000000, chẵn':>15} ✓ {doc_so_tien(5_000_000, chan=True)}")
for gia_tri in [1250000.0, "2.400.000", -350_000, 716666.67,
                10**12, "1,250,000", None]:
    try:
        print(f"{gia_tri!r:>15} ✓ {doc_so_tien(gia_tri)}")
    except ValueError as loi:
        print(f"{gia_tri!r:>15} ✗ {loi}")
