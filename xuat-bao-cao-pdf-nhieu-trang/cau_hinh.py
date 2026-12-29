"""Mọi thứ cần sửa khi dùng cho dữ liệu của bạn đều nằm ở file này."""
FILE_EXCEL = "du_lieu/van_don_T11_2026.xlsx"
SHEET = "Vận đơn"
FILE_PDF = "bao_cao/Bao_cao_giao_hang_T11_2026.pdf"

CONG_TY = "Công ty TNHH Giao vận Sông Hồng (tên giả định)"
KHACH_HANG = "Công ty CP Đồ gia dụng Minh An (tên giả định)"
KY = "tháng 11/2026"
NGAY_LAP = "01/12/2026"
GHI_CHU = "Dữ liệu tổng hợp, chỉ để minh họa"

# Tên cột trong file Excel -> tên ngắn dùng trong code
COT = {"Mã vận đơn": "ma", "Ngày tạo": "ngay_tao", "Tỉnh nhận": "tinh",
       "Hạn giao": "han", "Ngày giao": "ngay_giao",
       "Trạng thái": "trang_thai", "Lý do hoàn": "ly_do", "Cước": "cuoc"}

MAU_CHINH = (31, 78, 121)      # xanh đậm: tiêu đề, cột biểu đồ
MAU_CANH_BAO = (214, 96, 39)   # cam: ngày có tỷ lệ đúng hạn thấp
NGUONG_DUNG_HAN = 85           # dưới 85% đúng hạn thì tô cam
