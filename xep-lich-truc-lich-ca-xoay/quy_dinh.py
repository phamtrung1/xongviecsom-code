"""Quy định xếp ca MẪU của một cửa hàng giả định. Sửa file này cho đơn vị bạn."""
from datetime import date

NAM, THANG = 2027, 1
NGAY_LE = [date(2027, 1, 1)]                 # Tết Dương lịch

# Mã ca: (tên ca, giờ bắt đầu, giờ kết thúc). Kết thúc sớm hơn bắt đầu = qua đêm
CA = {
    "S": ("Sáng", "06:00", "14:00"),
    "C": ("Chiều", "14:00", "22:00"),
    "Đ": ("Đêm", "22:00", "06:00"),
}
# Số người cần cho mỗi ca
CAN_NGAY_THUONG = {"S": 2, "C": 2, "Đ": 1}
CAN_CUOI_TUAN = {"S": 3, "C": 2, "Đ": 1}     # thứ Bảy, Chủ nhật và ngày lễ

NGHI_GIUA_HAI_CA = 12                       # giờ nghỉ tối thiểu giữa hai ca
TOI_DA_NGAY_LIEN_TIEP = 6                   # làm tối đa 6 ngày liền thì nghỉ
THU_TU_XEP = ["Đ", "S", "C"]                # ca khó xếp nhất xếp trước

FILE_NHAN_VIEN = "du_lieu/nhan_vien.csv"
FILE_NGHI = "du_lieu/dang_ky_nghi.csv"
