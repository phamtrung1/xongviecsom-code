"""Tính các chỉ số từ file Excel và in ra để đối chiếu trước khi làm HTML."""
from chi_so import doc_excel, tinh, so_vn, trieu, phan_tram

don, muc_tieu = doc_excel("du_lieu/ban_hang_T10_T11_2026.xlsx")
cs = tinh(don, muc_tieu, "2026-11")

print(f"Doanh thu tháng 11: {so_vn(cs['tong'])} đ "
      f"({cs['so_don']} đơn)")
print(f"Tháng 10: {so_vn(cs['tong_truoc'])} đ ({cs['so_don_truoc']} đơn)")
print(f"Thay đổi so với tháng 10: {phan_tram(cs['doi'])}")
print(f"Đã thu {so_vn(cs['da_thu'])} đ · còn phải thu {so_vn(cs['cong_no'])} đ")
print("Theo nhân viên (triệu đồng, so với mục tiêu):")
for nv in cs["nhan_vien"]:
    nhan = "đạt" if nv["dat"] else "chưa đạt"
    print(f"  {nv['ten']:<16}{trieu(nv['doanh_thu']):>7} / "
          f"{trieu(nv['muc_tieu']):>5}  {phan_tram(nv['ty_le']):>7}  {nhan}")
print(f"Đạt mục tiêu: {cs['so_dat']}/{len(cs['nhan_vien'])} nhân viên")
print("Khách còn nợ nhiều nhất (đồng):")
for k in cs["khach_no"]:
    print(f"  {k['ten']:<24}{so_vn(k['no']):>12}")
