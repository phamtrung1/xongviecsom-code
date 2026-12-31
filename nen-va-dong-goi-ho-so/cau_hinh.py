"""Cấu hình đóng gói hồ sơ. Sửa file này cho khớp thư mục của bạn."""
DANH_SACH = "danh_sach_khach_hang.xlsx"   # file Excel danh sách khách hàng
COT_MA, COT_TEN, COT_EMAIL = "Mã KH", "Tên khách hàng", "Email nhận"
THU_MUC_GOC = "ho_so_Q4"                   # thư mục chứa toàn bộ hồ sơ
THU_MUC_RA = "dau_ra"                      # nơi ghi file ZIP và báo cáo
KY = "Q4-2026"                             # gắn vào tên file ZIP
GIOI_HAN_MB = 20                           # mỗi file ZIP tối đa 20 MB
MUC_NEN = 6                                # 0 (không nén) .. 9 (nén kỹ)

# Mã khách hàng ở đầu tên tệp: KH003, kh003, KH-003, KH 003, KH_003
MAU_MA = r"^KH[\s_-]?(\d{3})"
# Tệp hệ thống, tệp tạm: bỏ qua, không đóng gói
BO_QUA = (".DS_Store", "Thumbs.db", "desktop.ini")
BO_QUA_DAU = ("~$", ".")
# Xếp tệp vào thư mục con bên trong ZIP theo từ khóa trong tên tệp
NHOM = [("Hoa_don", ("hoa-don", "hoa don")),
        ("To_khai", ("to-khai", "to khai")),
        ("Bang_ke", ("bang-ke", "bang ke")),
        ("Anh_chup", (".jpg", ".jpeg", ".png"))]
NHOM_KHAC = "Khac"
