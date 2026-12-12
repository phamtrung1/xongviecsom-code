"""Quy định mẫu: thế nào là "ô thiếu" trong file đơn hàng của một shop.

Đây chỉ là VÍ DỤ. Hãy sửa theo file và cách làm việc của bạn.
"""
# Các cột của file đơn hàng (đúng thứ tự khi xuất ra Excel)
COT = ["Mã đơn", "Ngày đặt", "Khách hàng", "Mã tỉnh", "Sản phẩm",
       "Số lượng", "Đơn giá", "Nhân viên", "Ghi chú"]

# Cột bắt buộc phải có giá trị. "Ghi chú" để trống là bình thường.
BAT_BUOC = ["Ngày đặt", "Khách hàng", "Mã tỉnh", "Sản phẩm",
            "Số lượng", "Đơn giá"]

# Cột phải là số nguyên không âm (số 0 vẫn hợp lệ, ví dụ hàng tặng kèm)
COT_SO = ["Số lượng", "Đơn giá"]

# Báo cáo doanh thu theo tỉnh chỉ cần ba cột này
CHO_DOANH_THU = ["Mã tỉnh", "Số lượng", "Đơn giá"]

# Những cách viết được coi là "chưa có" (so sánh sau khi bỏ dấu cách hai đầu,
# không phân biệt hoa thường). CHÚ Ý: không có "na", vì NA là mã Nghệ An.
TOKEN_THIEU = {"", "-", "--", "?", "n/a", "null", "none",
               "chưa có", "chưa biết"}
