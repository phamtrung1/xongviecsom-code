"""Các thiết lập dùng chung cho cả bộ demo."""

# Danh sách tên chuẩn của 5 chi nhánh (mọi cách gõ khác sẽ quy về đây)
CHI_NHANH = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Cần Thơ", "Hải Phòng"]

# Các cột mà file nguồn bắt buộc phải có
COT_BAT_BUOC = ["Mã đơn", "Ngày", "Chi nhánh", "Mã NV", "Nhân viên",
                "Kênh bán", "Sản phẩm", "Số lượng", "Doanh thu"]

# Điều kiện ví dụ: đơn từ mức này trở lên là "đơn lớn" (đơn vị: đồng)
NGUONG_DON_LON = 20_000_000
