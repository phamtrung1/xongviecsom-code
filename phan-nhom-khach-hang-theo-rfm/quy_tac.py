"""Quy tắc phân nhóm RFM (VÍ DỤ của một shop giả định, sửa theo shop bạn)."""
import pandas as pd

NGAY_CHOT = pd.Timestamp("2026-12-15")     # ngày tính "bao lâu chưa mua"
TRANG_THAI_TINH = ["Hoàn thành"]           # chỉ tính đơn đã giao xong

# Điểm gần đây (R): số ngày từ lần mua cuối đến ngày chốt
MOC_R = [-1, 30, 60, 120, 240, 100_000]    # ≤30 | ≤60 | ≤120 | ≤240 | hơn
NHAN_R = [5, 4, 3, 2, 1]
# Điểm tần suất (F): số đơn hoàn thành
MOC_F = [0, 1, 2, 4, 7, 100_000]           # 1 | 2 | 3-4 | 5-7 | từ 8
NHAN_F = [1, 2, 3, 4, 5]
# Điểm giá trị (M): tổng tiền, chia 5 phần bằng nhau theo số khách
SO_PHAN_M = 5

# Nhóm: xét từ trên xuống, khách thuộc nhóm đầu tiên khớp điều kiện
NHOM = [
    ("VIP", lambda r, f, m: r >= 4 and f >= 4 and m >= 4,
     "Ưu đãi riêng, mời dùng thử sản phẩm mới"),
    ("Sắp rời bỏ", lambda r, f, m: r <= 2 and f >= 3,
     "Gọi hỏi thăm, gửi ưu đãi quay lại"),
    ("Trung thành", lambda r, f, m: r >= 3 and f >= 3,
     "Cảm ơn, tích điểm, giới thiệu bạn bè"),
    ("Khách mới", lambda r, f, m: r >= 4 and f == 1,
     "Hướng dẫn dùng, nhắc mua lần 2"),
    ("Tiềm năng", lambda r, f, m: r >= 4 and f == 2,
     "Gợi ý sản phẩm đi kèm"),
    ("Cần nhắc lại", lambda r, f, m: r == 3,
     "Nhắc nhẹ khi có hàng mới"),
    ("Ngủ đông", lambda r, f, m: True,
     "Chỉ gửi tin dịp lớn, không gửi dồn"),
]

# Tên cột trong file xuất đơn hàng và định dạng ngày
COT = {"ma_don": "Mã đơn", "ngay": "Ngày đặt", "sdt": "Số điện thoại",
       "ten": "Tên khách", "tien": "Tổng tiền", "trang_thai": "Trạng thái"}
DINH_DANG_NGAY = "%d/%m/%Y"
