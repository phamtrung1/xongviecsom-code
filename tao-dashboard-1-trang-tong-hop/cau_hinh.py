"""Mọi thứ cần sửa khi áp dụng cho dữ liệu của bạn nằm ở file này."""
FILE = "don_hang.xlsx"
SHEET = "Đơn hàng"
COT = {"Mã đơn": "ma", "Ngày": "ngay", "Nhân viên": "nv",
       "Sản phẩm": "sp", "Số lượng": "sl", "Thành tiền": "tien",
       "Trạng thái": "tt"}
TU_HUY = "hủy"                 # trạng thái chứa chữ này = đơn hủy
CHI_TIEU_NV = 16_000_000       # chỉ tiêu doanh thu tuần mỗi nhân viên (đồng)
NGUONG_CANH_BAO = 0.8          # dưới 80% chỉ tiêu thì đưa vào mục chú ý
NGUONG_NGAY = 0.2              # một ngày giảm từ 20% so với cùng thứ tuần trước
NGUONG_HUY = 0.015             # tỷ lệ hủy tăng từ 1,5 điểm %
TEN_NHOM = "Nhóm bán hàng · Cửa hàng Gia Dụng An Phú (giả định)"
PHONG = "fonts/BeVietnamPro-Regular.ttf"
PHONG_DAM = "fonts/BeVietnamPro-Bold.ttf"
RONG = 1080                    # ảnh dọc rộng 1080, vừa màn hình điện thoại
