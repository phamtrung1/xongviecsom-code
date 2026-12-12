"""Quy ước tính tuổi nợ. Chỉ là VÍ DỤ của một công ty giả định:
hãy sửa theo chính sách công nợ và chuẩn mực kế toán công ty bạn áp dụng."""

NGAY_CHOT = "30/09/2026"        # ngày chốt sổ, định dạng ngày/tháng/năm
CACH_TINH = "ngay_hoa_don"      # "ngay_hoa_don" hoặc "ngay_den_han"

# (tên nhóm, tuổi nợ tối đa tính bằng ngày); None = không giới hạn
NHOM = [
    ("0–30 ngày", 30),
    ("31–60 ngày", 60),
    ("61–90 ngày", 90),
    ("Trên 90 ngày", None),
]
CHUA_DEN_HAN = "Chưa đến hạn"   # chỉ dùng khi tính từ ngày đến hạn

# Tên cột trong file (bên trái) -> tên ngắn dùng trong code (bên phải)
COT = {
    "Số hóa đơn": "so_hd",
    "Khách hàng": "khach",
    "Ngày hóa đơn": "ngay_hd",
    "Hạn thanh toán": "han",
    "Số tiền": "so_tien",
    "Đã thu": "da_thu",
}
DINH_DANG_NGAY = "%d/%m/%Y"
