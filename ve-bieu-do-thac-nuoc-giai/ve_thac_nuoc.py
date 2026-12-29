"""Giải thích doanh thu tháng 11 tăng giảm so với tháng 10 bằng biểu đồ thác nước."""
import sys

from openpyxl import Workbook

from cau_noi import (chenh_lech, doc_du_lieu, phan_loai_khach, so_vn,
                     tao_cau_noi)
from xuat_excel import ghi_sheet

FILE_VAO = sys.argv[1] if len(sys.argv) > 1 else "don_hang.csv"
FILE_RA = "bao_cao_thac_nuoc.xlsx"

bang = doc_du_lieu(FILE_VAO)
thang = sorted(bang["Tháng"].unique())
if len(thang) != 2:
    sys.exit(f"Cần đúng 2 tháng, file có {len(thang)}: {thang}")
dau, cuoi = thang
print(f"Đọc {FILE_VAO}: {so_vn(len(bang))} dòng, hai tháng {dau} và {cuoi}")

# Dòng thiếu nhóm, khách hay chi nhánh sẽ rơi khỏi bảng tổng hợp -> dừng
thieu = bang[bang[["Khách hàng", "Nhóm hàng"]].isna().any(axis=1)]
if len(thieu):
    print("DỪNG LẠI: có dòng thiếu khách hàng hoặc nhóm hàng, chưa vẽ.")
    print(f"  * {len(thieu)} dòng, tổng {so_vn(thieu['Doanh thu'].sum())} đ")
    print("  * Mã đơn: " + ", ".join(thieu["Mã đơn"].head(5)))
    print("Cách sửa: điền nhóm hàng cho các dòng này rồi chạy lại.")
    sys.exit(1)

tong = bang.groupby("Tháng")["Doanh thu"].sum()
t_dau, t_cuoi = int(tong[dau]), int(tong[cuoi])
print(f"Doanh thu {dau}: {so_vn(t_dau / 1e6, 1)} triệu đồng")
print(f"Doanh thu {cuoi}: {so_vn(t_cuoi / 1e6, 1)} triệu đồng")
print(f"Chênh lệch: {(t_cuoi - t_dau) / 1e6:+,.1f} triệu đồng"
      .replace(",", "X").replace(".", ",").replace("X", "."))

bang["Loại khách"] = bang["Khách hàng"].map(phan_loai_khach(bang, dau, cuoi))
cach_xem = [  # (tên sheet, cột nhóm, số bước tối đa, tên gộp)
    ("Theo nhóm hàng", "Nhóm hàng", None, "Khác"),
    ("Theo loại khách", "Loại khách", None, "Khác"),
    ("Theo 5 khách lớn nhất", "Khách hàng", 5, "Khách còn lại"),
]
nhan_tong = {"dau": f"Tháng {dau[-2:]}/{dau[:4]}",
             "cuoi": f"Tháng {cuoi[-2:]}/{cuoi[:4]}"}
wb = Workbook()
wb.remove(wb.active)
for ten, cot, top_n, ten_khac in cach_xem:
    delta = chenh_lech(bang, cot, dau, cuoi)
    buoc = tao_cau_noi(t_dau, t_cuoi, delta, top_n, ten_khac)
    print(f"\n{ten}:")
    for b in buoc[1:-1]:
        print(f"  {b['nhan']:<26}{b['gia_tri'] / 1e6:>+9.1f}".replace(".", ","))
    print(f"  Cộng các bước: {so_vn(sum(b['gia_tri'] for b in buoc[1:-1]))} đ"
          f" = chênh lệch thật {so_vn(t_cuoi - t_dau)} đ -> khớp")
    ghi_sheet(wb, ten, buoc, nhan_tong, f"Doanh thu {ten.lower()}")
wb.save(FILE_RA)
print(f"\nĐã ghi {FILE_RA}: {len(wb.sheetnames)} sheet, mỗi sheet có biểu đồ")
