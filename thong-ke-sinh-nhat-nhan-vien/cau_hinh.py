"""Cấu hình mẫu cho script thống kê sinh nhật. Sửa file này theo công ty bạn."""
NAM = 2027                                   # năm cần lập lịch sinh nhật
FILE_NHAN_SU = "du_lieu/danh_sach_nhan_su.xlsx"
COT_CAN_CO = ["Mã NV", "Họ tên", "Phòng ban", "Ngày sinh", "Trạng thái"]
TRANG_THAI_NGHI = "Đã nghỉ việc"             # những người này không làm thiệp

# Ngày sinh gõ dạng chữ: chỉ nhận NGÀY trước, THÁNG sau, năm đủ 4 số
DINH_DANG_CHU = ["%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y"]
NAM_SINH_HOP_LE = (1955, 2010)               # ngoài khoảng này: cần kiểm tra

# Quy ước mẫu của công ty giả định (không phải quy định chung)
CHUC_SOM_KHI_NGHI = True        # thứ Bảy, Chủ nhật, ngày lễ: chúc ngày làm
                                # việc liền trước
NGAY_LE = ["01/01/2027", "30/04/2027", "01/05/2027", "02/09/2027"]
# ^ ví dụ; tự thêm Tết Nguyên đán, ngày nghỉ bù theo thông báo chính thức
NGAY_THAY_29_02 = (2, 28)                    # năm không nhuận: chúc 28/02

CONG_TY = "Công ty TNHH Thương mại Lam Giang"   # tên giả định
LOI_CHUC = [
    "Chúc {ten} tuổi mới thật nhiều sức khỏe, luôn vui và gặt hái "
    "thêm nhiều thành công.",
    "Cảm ơn {ten} đã đồng hành cùng công ty. Chúc {ten} một năm mới "
    "của tuổi thật bình an và hạnh phúc.",
    "Chúc {ten} sinh nhật vui vẻ, công việc thuận lợi và luôn giữ "
    "nụ cười thật tươi.",
]
