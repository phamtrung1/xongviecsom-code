"""Thử từng hàm với vài ô khó mà mình biết sẵn đáp án."""
import re

import pandas as pd

from ham_so_quy import doc_ngay, doc_so, khoa, phan_loai, so_vn

print("1) Tên cột -> khóa so sánh")
for ten in ["Số tiền thu", "Phiếu chi", "Tồn quỹ"]:
    print(f"  {ten!r:15} -> {khoa(ten)!r}")

print("2) Đọc số tiền")
for o in [1250000, 1250000.0, "1.250.000", "1,250,000", "1.250.000 đ", None, "-"]:
    print(f"  {o!r:16} -> {doc_so(o)}")
nguy_hiem = int(re.sub(r"\D", "", str(1250000.0)))
print(f"  Xóa ký tự lạ cả ô số 1250000.0 -> {so_vn(nguy_hiem)} (sai gấp 10 lần)")

print("3) Đọc ngày")
for o in ["05/03/2026", "5-3-2026", "31/02/2026", "5/3/26"]:
    kq = doc_ngay(o)
    print(f"  {o!r:14} -> {kq:%d/%m/%Y}" if kq else f"  {o!r:14} -> None (dừng, không đoán)")
tu_doan = pd.to_datetime("05/03/2026")
print(f"  pandas tự đoán '05/03/2026' -> {tu_doan:%d/%m/%Y}")

print("4) Phân loại khoản mục theo diễn giải")
for dg, huong in [("Thu tiền bán hàng lẻ", "thu"), ("mua van phong pham", "chi"),
                  ("Tiền xăng xe giao hàng", "chi"), ("Chi theo đề nghị chị Hà", "chi"),
                  ("Mua nước uống cho kho", "chi"), ("Thu hồi tiền đặt cọc", "thu")]:
    ten, khop = phan_loai(dg, huong)
    print(f"  {dg:26} -> {ten}" + ("" if khop else "  (không khớp luật)"))
