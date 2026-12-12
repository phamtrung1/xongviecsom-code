"""Quy định mẫu của một công ty GIẢ ĐỊNH: kỳ so sánh, ngưỡng tô màu, tên cột.

Mọi con số ở đây chỉ là ví dụ. Hãy sửa theo quy chế quản lý ngân sách của
công ty bạn.
"""
NAM = 2026
DEN_THANG = 9                    # so sánh lũy kế từ tháng 1 đến hết tháng này

NGUONG_CAM = 1.00                # thực hiện / kế hoạch trên 100%: vượt nhẹ
NGUONG_DO = 1.10                 # trên 110%: vượt nhiều

# Tên phòng ban viết khác chuẩn nhưng biết chắc là cùng một phòng
TEN_KHAC = {"P. Kinh doanh": "Kinh doanh"}

# Tên cột trong file -> tên ngắn dùng trong code
COT_KE_HOACH = {"Phòng ban": "phong", "Khoản mục": "muc",
                "Tháng": "thang", "Kế hoạch (đồng)": "kh"}
COT_THUC_HIEN = {"Số chứng từ": "ct", "Ngày": "ngay", "Phòng": "phong",
                 "Khoản mục": "muc", "Số tiền": "tien"}
DINH_DANG_NGAY = "%d/%m/%Y"


def trang_thai(ty_le):
    if ty_le > NGUONG_DO:
        return "Vượt nhiều"
    if ty_le > NGUONG_CAM:
        return "Vượt nhẹ"
    return "Trong kế hoạch"
