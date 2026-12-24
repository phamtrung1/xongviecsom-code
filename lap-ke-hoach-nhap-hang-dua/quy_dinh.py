"""Các quy định của shop: sửa ở đây, không phải sửa code tính toán."""
from datetime import date

NGAY_CHOT = date(2026, 12, 14)     # ngày chốt số liệu tồn kho và đơn hàng
SO_NGAY_TINH = 28                  # tính tốc độ bán trên 28 ngày gần nhất
NGAY_DU_PHONG = 5                  # số ngày bán dự phòng, phòng giao trễ
NGAY_PHU_THEM = 14                 # mỗi lần nhập nên đủ bán thêm 14 ngày
NGAY_CANH_BAO_THEM = 7             # báo "sắp tới hạn" khi còn dưới hạn 7 ngày
NGAY_TON_NHIEU = 90                # còn bán trên 90 ngày: coi là tồn nhiều
NGAY_LOAI_TRU = [date(2026, 12, 12)]   # ngày khuyến mãi 12/12, không tính
