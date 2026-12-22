"""Cấu hình báo cáo tháng: đổi thư mục, tên cột hay quy tắc thì sửa ở đây."""
THU_MUC_VAO = "du_lieu"                  # nơi phần mềm bán hàng xuất file
MAU_TEN_FILE = "don_hang_{thang}.csv"    # {thang} có dạng 2026-11
THU_MUC_RA = "bao_cao"
TEN_BAO_CAO = "Bao_cao_ban_hang_{thang}.xlsx"

COT = {"Ngày": "ngay", "Mã đơn": "ma_don", "Nhân viên": "nhan_vien",
       "Khách hàng": "khach", "Nhóm hàng": "nhom", "Thành tiền": "tien",
       "Trạng thái": "trang_thai"}
DINH_DANG_NGAY = "%d/%m/%Y"
BO_QUA_TRANG_THAI = ["Đã hủy"]           # không tính vào doanh thu
SO_THANG_XU_HUONG = 6                    # biểu đồ đường: 6 tháng gần nhất
