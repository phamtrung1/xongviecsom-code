"""Tạo bảng công việc GIẢ LẬP: mở cửa hàng thứ hai của một công ty giả định.

Dữ liệu tổng hợp, seed cố định 2026. Bảng cố ý có vài ô nhập kiểu "tay"
(mã viết thường, số ngày kèm chữ, % xong dạng chữ) như file nhóm hay gửi.
"""
import random
from datetime import datetime

import pandas as pd

rd = random.Random(2026)

# (mã, công việc, người, số ngày, làm sau việc, bắt đầu cố định, % xong)
VIEC = [
    ("T01", "Chốt mặt bằng, ký hợp đồng thuê", "Lan", 5, "", datetime(2026, 11, 2), 100),
    ("T02", "Thiết kế bố trí cửa hàng", "Hùng", 6, "T01", None, 100),
    ("T03", "Xin giấy phép kinh doanh", "Mai", "8 ngày", "T01", None,
     f"{rd.choice([50, 60, 70])}%"),
    ("T04", "Thi công sàn, vách ngăn", "Đức", 10, "T02", None,
     f"{rd.choice([20, 30, 40])} %"),
    ("T05", "Lắp điện, mạng, camera", "Đức", 5, "T04", None, 0),
    ("T06", "Đặt nội thất trưng bày", "Hùng", 7, "T02", None,
     rd.choice([10, 20, 30])),
    ("T07", "Tuyển nhân viên bán hàng", "Mai", "9 ngày", "T03", None, 0),
    ("T08", "Đào tạo nhân viên", "Lan", 4, "T07, T05", None, 0),
    ("t09", "Nhập hàng, trưng bày", "Hùng", 5, "T05; T06", None, 0),
    ("T 10", "Cài máy POS, phần mềm", "Thảo", 3, "T05", None, 0),
    ("T11", "Chạy thử nội bộ", "Thảo", 2, "T08, T09, T10", None, 0),
    ("T12", "Truyền thông khai trương", "Mai", "6 ngày", "T03", None, 0),
    ("T13", "Khai trương", "Lan", 1, "T11, T12", None, 0),
    ("T14", "Nghiệm thu bàn giao thi công", "Đức", 2, "T05", None, 0),
]
COT = ["Mã", "Công việc", "Người phụ trách", "Số ngày", "Làm sau việc",
       "Bắt đầu cố định", "% xong"]

bang = pd.DataFrame(VIEC, columns=COT)
bang.to_excel("cong_viec.xlsx", index=False, sheet_name="Công việc")

so_nguoi = bang["Người phụ trách"].nunique()
ma_la = sum(m != m.upper().replace(" ", "") for m in bang["Mã"])
ngay_chu = sum(isinstance(o, str) for o in bang["Số ngày"])
phan_tram_chu = sum(isinstance(o, str) for o in bang["% xong"])
nhieu_truoc = sum(len(str(o).replace(";", ",").split(",")) > 1
                  for o in bang["Làm sau việc"])
print(f"Đã tạo cong_viec.xlsx: {len(bang)} việc, {so_nguoi} người phụ trách")
print("Dự án giả định: mở cửa hàng thứ hai, bắt đầu 02/11/2026")
print("Ô nhập kiểu tay, cố ý cài sẵn:")
print(f"  {ma_la} mã việc viết thường hoặc có dấu cách")
print(f"  {ngay_chu} ô số ngày kèm chữ ('8 ngày')")
print(f"  {phan_tram_chu} ô % xong dạng chữ ('60%')")
print(f"  {nhieu_truoc} việc làm sau nhiều việc khác (ngăn bằng , hoặc ;)")
