"""QUY ĐỊNH MẪU để tính hoa hồng. Đây chỉ là VÍ DỤ của một cửa hàng giả định,
hãy sửa cho đúng thỏa thuận hoa hồng bạn đã ký với cộng tác viên."""

THANG = "11/2026"                    # tháng cần tính (theo ngày đặt đơn)
FILE_DON = "du_lieu/don_hang_T11_2026.csv"
FILE_CTV = "du_lieu/danh_sach_ctv.csv"

# Bậc thang LŨY TIẾN TỪNG PHẦN: mỗi đoạn doanh số một tỷ lệ riêng (đồng).
# (từ, đến, tỷ lệ %)  -  đoạn cuối không có trần
BAC_THANG = [
    (0,           20_000_000,  3),
    (20_000_000,  50_000_000,  5),
    (50_000_000, 100_000_000,  7),
    (100_000_000, None,       10),
]

TRANG_THAI_TINH = ["Hoàn thành"]     # chỉ đơn này được tính doanh số
# Doanh số của đơn = Tiền hàng - Giảm giá. Phí vận chuyển KHÔNG tính.

COT = {                              # tên cột trong file xuất từ sàn / phần mềm
    "Mã đơn": "ma_don",
    "Ngày đặt": "ngay",
    "Mã CTV": "ma_ctv",
    "Tiền hàng": "tien_hang",
    "Giảm giá": "giam_gia",
    "Phí vận chuyển": "phi_ship",
    "Trạng thái": "trang_thai",
}
DINH_DANG_NGAY = "%d/%m/%Y %H:%M"
