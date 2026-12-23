"""Cấu hình khảo sát: sửa file này cho khớp với Form của bạn."""
FILE_KHAO_SAT = "du_lieu/khao_sat_cuoi_nam_2026.csv"   # CSV tải từ Form
FILE_NHAN_SU = "du_lieu/nhan_su.csv"                   # Mã NV, Phòng ban
FILE_BAO_CAO = "bao_cao_khao_sat_2026.xlsx"

NGAY_MO, NGAY_DONG = "01/12/2026", "15/12/2026"   # ngoài khoảng: phiếu thử
DINH_DANG_GIO = "%d/%m/%Y %H:%M:%S"               # cột Dấu thời gian

# Tên câu hỏi trên Form (đúng từng chữ) -> tên ngắn dùng trong code
COT = {
    "Dấu thời gian": "thoi_gian",
    "Mã nhân viên": "ma_nv",
    "Phòng ban": "phong_ban",
    "Mức hài lòng với môi trường làm việc": "moi_truong",
    "Mức hài lòng với chế độ phúc lợi": "phuc_loi",
    "Mức hài lòng với cơ hội đào tạo": "dao_tao",
    "Bạn muốn được đào tạo thêm về chủ đề nào?": "chu_de",
    "Hình thức học bạn muốn": "hinh_thuc",
    "Góp ý thêm cho công ty": "gop_y",
}

# Câu hỏi thang điểm 1-5; chọn 4 hoặc 5 được tính là hài lòng
THANG_DIEM = {"moi_truong": "Môi trường làm việc",
              "phuc_loi": "Chế độ phúc lợi",
              "dao_tao": "Cơ hội đào tạo"}
HAI_LONG_TU = 4

# Câu hỏi hộp kiểm: chép đúng các lựa chọn trên Form (có lựa chọn chứa dấu phẩy)
LUA_CHON_DAO_TAO = [
    "Tin học văn phòng (Word, Excel)",
    "Kỹ năng giao tiếp, đàm phán",
    "Ngoại ngữ",
    "An toàn lao động",
    "Quản lý thời gian",
]
