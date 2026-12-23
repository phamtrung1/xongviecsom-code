"""Mọi thông số của thẻ nằm ở đây: sửa file này, không cần sửa code."""
CONG_TY = "CÔNG TY CP THỰC PHẨM HỒNG LAM"      # tên công ty giả định
TIEN_TO_QR = "HONGLAM:"                         # QR chỉ chứa tiền tố + mã NV
HIEU_LUC = "Hiệu lực đến 31/12/2027"

FILE_DANH_SACH = "danh_sach_nhan_vien.xlsx"
THU_MUC_ANH = "anh_the"
COT = {"ma": "Mã NV", "ten": "Họ tên", "bo_phan": "Bộ phận",
       "chuc_danh": "Chức danh"}
MAU_MA_NV = r"NV\d{4}"                          # NV + 4 chữ số

# Thẻ dọc khổ CR80 (54 x 85,6 mm), vẽ ở 300 dpi
DPI = 300
RONG_MM, CAO_MM = 54, 85.6
ANH_TOI_THIEU = (300, 400)                      # px, khung ảnh 3 x 4
MAU_BO_PHAN = {
    "Hành chính – Nhân sự": "#1F6F54",
    "Kế toán": "#1E5AA8",
    "Kinh doanh": "#C2410C",
    "Kho vận": "#6D28D9",
    "Sản xuất": "#B91C1C",
}

# Trang in A4: 3 cột x 3 hàng = 9 thẻ mỗi trang
COT_A4, HANG_A4, KHE_MM = 3, 3, 6
