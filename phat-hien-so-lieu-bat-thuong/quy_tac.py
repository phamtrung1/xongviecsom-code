"""Quy tắc phát hiện chi phí bất thường. Đây là VÍ DỤ của một công ty giả định:
hãy chỉnh các con số cho hợp với quy mô chi phí của đơn vị bạn."""

SO_THANG_LICH_SU = 6        # so mỗi khoản với chính nó trong 6 tháng liền trước
DIEM_NGUONG = 3.5           # điểm lệch từ 3,5 trở lên (tăng hoặc giảm) là bất thường
NGUONG_TIEN = 5_000_000     # chênh lệch dưới 5 triệu đồng thì bỏ qua, dù % lớn
SAN_TY_LE = 0.10            # độ lệch tối thiểu: 10% mức thường ...
SAN_TIEN = 500_000          # ... và không dưới 500.000 đồng
GAP_GO_THUA_0 = 8           # phiếu lớn gấp 8 lần phiếu thường: nghi gõ thừa số 0
NGUONG_PHIEU = 2_000_000    # soi từng phiếu: chỉ xét phiếu từ 2 triệu đồng

# Tên cột trong file sổ chi phí -> tên ngắn dùng trong code
COT = {"Ngày": "ngay", "Số phiếu": "so_phieu", "Chi nhánh": "chi_nhanh",
       "Khoản mục": "khoan_muc", "Diễn giải": "dien_giai",
       "Số tiền": "so_tien"}
DINH_DANG_NGAY = "%d/%m/%Y"  # dùng khi cột ngày là chữ, ví dụ 05/03/2026
FILE_KET_QUA = "chi_phi_bat_thuong.xlsx"


def vnd(so):
    """1250000 -> '1.250.000' (dấu chấm phân cách hàng nghìn)."""
    return f"{so:,.0f}".replace(",", ".")
