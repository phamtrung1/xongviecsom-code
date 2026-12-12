"""Tiêu chí chọn việc nên tự động hóa: chỉ là VÍ DỤ, hãy sửa cho nhóm của bạn."""
# Nhật ký ghi trong 4 tuần, coi như một tháng làm việc
NHAT_KY = "du_lieu/nhat_ky_cong_viec.csv"
DAC_DIEM = "du_lieu/dac_diem_viec.csv"

# Sau khi có script, vẫn dành 20% thời gian để soát lại kết quả
TY_LE_SOAT_LAI = 0.20
# Mỗi tháng tốn khoảng nửa giờ sửa script khi file đầu vào thay đổi
GIO_BAO_TRI_THANG = 0.5

# Ngưỡng hoàn vốn (tháng) = giờ viết script / giờ tiết kiệm mỗi tháng
LAM_NGAY = 2      # hoàn vốn trong 2 tháng: làm ngay
XEP_HANG = 6      # trong 6 tháng: xếp vào hàng chờ

# Thứ tự ưu tiên khi in bảng xếp hạng
THU_TU = ["Làm ngay", "Xếp hàng", "Chưa đáng", "Không đáng",
          "Chờ ổn định", "Chuẩn hóa trước", "Giữ làm tay"]
