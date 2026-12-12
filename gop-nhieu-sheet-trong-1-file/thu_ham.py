"""Thử các hàm nhận diện với những ô khó, trước khi chạy trên cả file."""
from datetime import datetime

from quy_tac import doc_ngay, doc_tien, khoa, thang_tu_ten_sheet

print("Tên sheet           -> tháng")
for ten in ["T01", "Tháng 2", "T3-2026", "thang 04", "T6 ", "T3-2026 (2)",
            "Tháng 13", "T5-2025", "Tổng hợp", "Feb"]:
    thang = thang_tu_ten_sheet(ten)
    print(f"  {repr(ten):<18}-> {thang if thang else 'không phải sheet tháng'}")

print("Tên cột             -> khóa so sánh")
for ten in ["Số tiền (đ)", "Thành tiền", "Ngày CT", "Diễn giải"]:
    print(f"  {repr(ten):<18}-> {khoa(ten)!r}")

print("Ô số tiền           -> số")
for o in [1250000, 1250000.0, "1.250.000", "1.250.000 đ", "1,25 triệu"]:
    print(f"  {repr(o):<18}-> {doc_tien(o)}")

print("Ô ngày              -> ngày")
for o in [datetime(2026, 4, 5), "05/04/2026", "2026-04-05", "5/4"]:
    kq = doc_ngay(o)
    hien = kq.strftime("%d/%m/%Y") if kq == kq else "không đọc được"
    nhan = "(ô ngày thật)" if isinstance(o, datetime) else repr(o)
    print(f"  {nhan:<18}-> {hien}")
