"""Quy định kiểm tra sổ quỹ tiền mặt: chỉ là VÍ DỤ của một công ty giả định.
Sửa các dòng dưới đây cho khớp với sổ quỹ của bạn."""
from datetime import date

KY_DAU, KY_CUOI = date(2026, 11, 1), date(2026, 11, 30)   # kỳ kiểm tra
TON_DAU_KY = 45_000_000        # tồn quỹ đầu kỳ (đồng), lấy từ sổ kỳ trước
TIEN_TO_THU, TIEN_TO_CHI = "PT", "PC"                     # phiếu thu, phiếu chi
DINH_DANG_NGAY = "%d/%m/%Y"
COT = {                        # tên ngắn dùng trong code : tên cột trong file
    "ngay": "Ngày",
    "so_ct": "Số chứng từ",
    "dien_giai": "Diễn giải",
    "thu": "Thu (đồng)",
    "chi": "Chi (đồng)",
}
FILE_KIEM_KE = "du_lieu/kiem_ke.csv"
COT_KIEM_KE = ("Ngày", "Tiền mặt đếm thực tế (đồng)")
