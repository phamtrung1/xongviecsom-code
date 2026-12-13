"""Quy định mẫu để lập sổ chi tiết công nợ phải thu (ví dụ công ty giả định)."""

# Kỳ lập sổ: tháng 11/2026, tài khoản 131 (phải thu của khách hàng)
KY_TU = "01/11/2026"
KY_DEN = "30/11/2026"
DINH_DANG_NGAY = "%d/%m/%Y"
TAI_KHOAN = "131"
CONG_TY = "Công ty TNHH Xong Việc Mẫu (giả định)"

# Loại giao dịch làm tăng nợ (ghi Nợ) và làm giảm nợ (ghi Có)
LOAI_NO = ["Bán hàng"]
LOAI_CO = ["Thu tiền", "Hàng bán trả lại", "Chiết khấu thanh toán"]

# Tên cột trong file giao dịch xuất từ phần mềm
COT_GIAO_DICH = ["Ngày", "Số chứng từ", "Mã KH", "Loại giao dịch",
                 "Diễn giải", "Số tiền"]
# Tên cột trong file số dư đầu kỳ
COT_DAU_KY = ["Mã KH", "Tên khách hàng", "Dư nợ đầu kỳ", "Dư có đầu kỳ"]
