"""Cấu hình sắp xếp: muốn đổi quy tắc thì sửa ở đây, không cần sửa code chính."""
THU_MUC_DICH = "Đã sắp xếp"      # tạo bên trong thư mục cần dọn
THU_MUC_TRUNG = "Trùng lặp"      # file trùng nội dung: chuyển vào đây, KHÔNG xóa
NHAT_KY = "nhat_ky_sap_xep.csv"  # ghi lại mọi lần chuyển, để hoàn tác
DINH_DANG_THANG = "%Y-%m"        # thư mục con theo tháng, ví dụ 2026-11

LOAI_FILE = {
    "PDF": [".pdf"],
    "Excel": [".xlsx", ".xls", ".xlsm", ".csv"],
    "Word": [".docx", ".doc"],
    "PowerPoint": [".pptx", ".ppt"],
    "Ảnh": [".jpg", ".jpeg", ".png", ".heic", ".webp"],
    "Video và âm thanh": [".mp4", ".mov", ".mp3", ".m4a"],
    "File nén": [".zip", ".rar", ".7z"],
    "Cài đặt": [".exe", ".msi", ".dmg", ".pkg"],
}
LOAI_KHAC = "Khác"               # đuôi không có trong danh sách trên

# Những file KHÔNG đụng tới
DANG_TAI_DO = [".crdownload", ".part", ".download", ".tmp"]
TEN_HE_THONG = ["desktop.ini", "thumbs.db"]
TIEN_TO_BO_QUA = [".", "~$"]     # file ẩn; file khóa khi Word, Excel đang mở
