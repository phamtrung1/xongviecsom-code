"""Quy tắc KPI MẪU của một công ty giả định. Sửa theo quy chế công ty bạn."""
THANG = "11/2026"                     # tháng làm báo cáo (mm/yyyy)
TRANG_THAI_TINH = ["Hoàn thành"]      # chỉ đơn ở trạng thái này mới tính

# Trọng số hai chỉ tiêu (cộng lại bằng 1)
TRONG_SO_DS = 0.7                     # doanh số
TRONG_SO_KH = 0.3                     # khách hàng mới
TRAN = 1.2                            # mỗi chỉ tiêu tính tối đa 120%

# Xếp loại theo điểm KPI: đạt từ ngưỡng trở lên
XEP_LOAI = {"A": 1.00, "B": 0.85, "C": 0.70, "D": 0.0}

# Tên cột của hai file đầu vào
COT_CHI_TIEU = ["Mã NV", "Họ tên", "Chi nhánh", "Chỉ tiêu doanh số",
                "Chỉ tiêu KH mới"]
COT_DON_HANG = ["Số đơn", "Ngày", "Mã NV", "Mã KH", "Khách mới",
                "Doanh thu", "Trạng thái"]
DINH_DANG_NGAY = "%d/%m/%Y"
