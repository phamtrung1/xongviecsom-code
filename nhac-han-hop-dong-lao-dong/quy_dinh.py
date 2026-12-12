"""Quy định nhắc hạn MẪU của một công ty giả định: sửa theo công ty bạn."""
from datetime import date

NGAY_CHOT = date(2026, 12, 1)    # ngày lập báo cáo; đặt None để lấy hôm nay
MOC_NHAC = [                     # (hết hạn trong vòng bao nhiêu ngày, tên mức)
    (30, "Hết hạn trong 30 ngày"),
    (60, "Hết hạn sau 31–60 ngày"),
]
HAN_KY_MOI = 30                  # số ngày sau khi hết hạn để ký HĐ mới
HAN_PHAN_HOI = 7                 # trưởng phòng phản hồi trong 7 ngày

DANG_LAM, DA_NGHI = "Đang làm việc", "Đã nghỉ việc"
COT = {                          # tên cột trong file nhân sự -> tên ngắn
    "Mã NV": "ma", "Họ tên": "ten", "Phòng ban": "phong",
    "Số HĐ": "so_hd", "Loại HĐ": "loai_goc",
    "Ngày bắt đầu": "bat_dau", "Ngày kết thúc": "ket_thuc",
    "Trạng thái": "trang_thai",
}
DINH_DANG_NGAY = "%d/%m/%Y"      # ô ngày gõ dạng chữ: ngày/tháng/năm
TEP_MAC_DINH = "du_lieu/danh_sach_hop_dong.xlsx"
