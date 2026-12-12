"""Cấu hình phân tích ABC. Muốn đổi ngưỡng, cột hay trạng thái: sửa file này."""
FILE_DON = "du_lieu/don_hang_Q3_2026.csv"
FILE_DANH_MUC = "du_lieu/danh_muc_san_pham.csv"
KY = "Q3/2026"
SO_THANG = 3                 # số tháng của kỳ, dùng để tính số tháng tồn kho

NGUONG_A = 0.80              # nhóm A: các mã tạo nên 80% đầu tiên
NGUONG_B = 0.95              # nhóm B: từ 80% đến 95%, còn lại là nhóm C
KHONG_BAN = "Không bán"      # mã có trong danh mục nhưng cả kỳ không bán được
THANG_TON_CAN_XEM = 6        # tồn kho đủ bán quá 6 tháng thì đưa vào danh sách xem

TRANG_THAI_TINH = ["Giao thành công"]    # bỏ đơn hủy, đơn hoàn

# Tên cột trong file của bạn -> tên ngắn dùng trong code
COT_DON = {"Mã đơn": "ma_don", "Ngày đặt": "ngay", "Mã SP": "ma_sp",
           "Số lượng": "so_luong", "Đơn giá": "don_gia",
           "Trạng thái": "trang_thai"}
COT_DANH_MUC = {"Mã SP": "ma_sp", "Tên sản phẩm": "ten_sp",
                "Nhóm hàng": "nhom_hang", "Giá vốn": "gia_von",
                "Tồn kho": "ton_kho"}

GOI_Y = {"A": "Không để hết hàng, kiểm tồn hằng tuần",
         "B": "Theo dõi hằng tháng, nhập theo nhu cầu",
         "C": "Nhập ít, cân nhắc bán kèm hoặc gộp combo",
         KHONG_BAN: "Xem lại: giảm giá xả hàng hoặc ngừng nhập"}
