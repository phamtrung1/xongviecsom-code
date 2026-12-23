"""Thiết lập tính khấu hao. Sửa file này cho khớp sổ tài sản của bạn."""
NAM = 2026                        # năm cần lập bảng khấu hao
NGUONG_TSCD = 30_000_000          # nguyên giá dưới mức này: tách ra để kiểm tra

# Tên cột trong file danh sách tài sản -> tên ngắn dùng trong code
COT = {
    "Mã TS": "ma",
    "Tên tài sản": "ten",
    "Nhóm": "nhom",
    "Ngày đưa vào sử dụng": "ngay_sd",
    "Nguyên giá (đồng)": "nguyen_gia",
    "Thời gian khấu hao (năm)": "so_nam",
    "Ngày thanh lý": "ngay_tl",
}
DINH_DANG_NGAY = "%d/%m/%Y"       # 18/03/2026
