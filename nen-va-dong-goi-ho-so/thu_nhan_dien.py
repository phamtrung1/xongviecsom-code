"""Thử ba hàm nhỏ trên vài tên tệp lấy từ thư mục mẫu, trước khi chạy thật."""
from dong_goi import bo_dau, tim_ma, xep_nhom

VI_DU = ["KH001_hoa-don_T11-2026_204.pdf",
         "KH002 - to-khai-GTGT-Q4.pdf",
         "kh003_bang-ke-ban-ra_T10.csv",
         "KH-004 phieu-chi-01.jpg",
         "KH013_hoa-don_T12-2026_017.pdf",
         "bao-gia-dich-vu-ke-toan-2027.pdf"]
print(f"{'Tên tệp':<34}{'Mã KH':<8}Thư mục trong ZIP")
for ten in VI_DU:
    print(f"{ten:<34}{str(tim_ma(ten)):<8}{xep_nhom(ten)}")
print()
for ten in ["Công ty TNHH Vận tải Đông Hải", "Hộ kinh doanh Bánh mì Hương Quê"]:
    print(f"{ten} -> {bo_dau(ten)}")
