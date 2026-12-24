"""Cấu hình tìm file trùng lặp: sửa ở đây cho khớp ổ của bạn."""
THU_MUC_QUET = "O_chung_ke_toan"        # thư mục cần quét (gồm thư mục con)

# Thư mục "chính thức": bản nằm ở đây được ưu tiên giữ lại.
# Trùng giữa 2 thư mục chính thức thì chỉ báo "CẦN XEM", không chuyển.
UU_TIEN = ["Hop_dong", "Hoa_don_2026", "Bao_cao_thang", "Anh_chung_tu"]

# Đuôi tên mà Windows, macOS, trình duyệt hay tự thêm khi sao chép
DAU_HIEU_BAN_SAO = r"( - Copy| - Sao chép| \(\d+\)$|^Copy of | copy$)"

BO_QUA_TIEN_TO = (".", "~$")            # file ẩn, file khóa của Office
KICH_THUOC_DAU = 4096                   # số byte đầu dùng để lọc nhanh

THUNG_CHO_XOA = "_Cho_xoa"              # file thừa chuyển vào đây, chưa xóa
BAO_CAO = "bao_cao_trung.csv"           # kế hoạch để bạn soát
NHAT_KY = "nhat_ky.csv"                 # ghi lại mọi lần chuyển, để khôi phục
