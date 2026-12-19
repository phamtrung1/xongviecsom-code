"""Cấu hình làm thêm giờ của một công ty GIẢ ĐỊNH. Sửa theo quy định công ty bạn."""
NAM, THANG = 2026, 11                 # tháng cần tính
NGAY_LAM_VIEC = [0, 1, 2, 3, 4]       # thứ Hai = 0 ... thứ Sáu = 4
NGAY_LE = []                          # dạng "dd/mm/yyyy"; tháng 11 không có

# Mức trần giờ làm thêm (giờ). Đối chiếu văn bản pháp luật đang có hiệu lực.
TRAN_NGAY_THUONG = 4                  # một ngày làm việc
TRAN_NGAY_NGHI = 12                   # một ngày nghỉ hằng tuần, ngày lễ
TRAN_TUAN = 12                        # quy định nội bộ của công ty
TRAN_THANG = 40
TRAN_NAM = 200
TY_LE_SAP_CHAM = 0.8                  # từ 80% mức trần: "Sắp chạm"

# Tên cột trong file xuất từ phần mềm / biểu mẫu đăng ký làm thêm
COT = {"ma_nv": "Mã NV", "ho_ten": "Họ tên", "phong": "Phòng ban",
       "ngay": "Ngày", "tu": "Từ giờ", "den": "Đến giờ"}
DINH_DANG_NGAY = "%d/%m/%Y"           # ví dụ 05/11/2026
FILE_LUY_KE = "du_lieu/luy_ke_T1_T10_2026.csv"   # giờ đã làm từ đầu năm
