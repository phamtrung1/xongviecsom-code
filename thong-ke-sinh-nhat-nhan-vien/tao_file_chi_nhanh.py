"""Giả lập hai file nhân sự gửi lên từ chi nhánh (dữ liệu giả, seed cố định):
- Đà Nẵng: có 2 dòng tên bảng phía trên, tiêu đề nằm ở dòng 4.
- Cần Thơ: cột ngày sinh lại đặt tên là "Sinh ngày"."""
import random
from datetime import datetime, timedelta

from openpyxl import Workbook

rd = random.Random(43)
TEN = ["Lê Thu Hà", "Phan Quốc Bảo", "Trần Mỹ Linh", "Võ Đức Tâm",
       "Hồ Kim Oanh", "Đỗ Gia Phong", "Mai Thanh Vy", "Ngô Hữu Long"]


def tao(duong_dan, cot_ngay, dong_ten):
    wb = Workbook()
    ws = wb.active
    for d in dong_ten:
        ws.append([d])
    ws.append(["Mã NV", "Họ tên", "Phòng ban", cot_ngay, "Trạng thái"])
    for i, ten in enumerate(TEN, 1):
        sinh = datetime(1975, 1, 1) + timedelta(days=rd.randint(0, 9000))
        ws.append([f"DN{i:03d}", ten, "Kinh doanh", sinh, "Đang làm việc"])
        ws.cell(ws.max_row, 4).number_format = "dd/mm/yyyy"
    wb.save(duong_dan)


tao("du_lieu/chi_nhanh_da_nang.xlsx", "Ngày sinh",
    ["DANH SÁCH NHÂN SỰ CHI NHÁNH ĐÀ NẴNG", "Cập nhật: 15/12/2026", None])
tao("du_lieu/chi_nhanh_can_tho.xlsx", "Sinh ngày", [])
print("Đã tạo 2 file chi nhánh (dữ liệu giả lập, 8 người mỗi file):")
print("  du_lieu/chi_nhanh_da_nang.xlsx : 3 dòng phía trên, tiêu đề ở dòng 4")
print("  du_lieu/chi_nhanh_can_tho.xlsx : cột ngày sinh tên là 'Sinh ngày'")
