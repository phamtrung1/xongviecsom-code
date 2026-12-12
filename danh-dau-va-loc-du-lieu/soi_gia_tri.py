"""Liệt kê mọi giá trị khác nhau của cột "Mã tỉnh" kèm số lần xuất hiện.

Dùng để nhìn thấy các cách viết "chưa có" TRƯỚC khi khai báo trong quy_dinh.py.
repr() hiện cả dấu cách ở hai đầu, ví dụ '   '.
"""
from thieu import doc_file

df = doc_file("du_lieu/don_hang_T10_2026.csv")
dem = df["Mã tỉnh"].value_counts()
print(f"Cột Mã tỉnh: {len(dem)} giá trị khác nhau trong {len(df)} dòng")
for gia_tri, so_lan in dem.items():
    print(f"  {gia_tri!r:<12}{so_lan:>4} dòng")
