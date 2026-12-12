"""Quy định tính doanh thu: VÍ DỤ của một shop online giả định.

Sửa file này cho khớp cách công ty bạn tính doanh thu, không cần đụng
vào code chính.
"""
FILE = "du_lieu/don_hang.csv"

# tên cột trong file xuất đơn hàng -> tên ngắn dùng trong code
COT = {"Mã đơn": "ma", "Ngày đặt": "luc", "Trạng thái": "trang_thai",
       "Tiền hàng": "tien"}
DINH_DANG_NGAY = "%d/%m/%Y %H:%M"

# trạng thái được tính vào doanh thu, và toàn bộ trạng thái đã biết
TINH_DOANH_THU = ["Hoàn thành", "Đang giao"]
TRANG_THAI_BIET = ["Hoàn thành", "Đang giao", "Đã huỷ", "Hoàn hàng"]
