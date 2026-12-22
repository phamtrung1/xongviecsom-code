"""Quy định công tác phí MẪU của một công ty giả định (không phải quy định
pháp luật). Muốn đổi cách tính, chỉ sửa file này, không cần sửa code."""
KY = "11/2026"                       # kỳ thanh toán
PHU_CAP_NGAY = 150_000               # phụ cấp lưu trú, đồng cho mỗi ngày
NGUONG_CHUNG_TU = 200_000            # khoản từ mức này phải có số chứng từ
TRAN_DEM = {"Hà Nội": 1_000_000, "TP. Hồ Chí Minh": 1_000_000,
            "Đà Nẵng": 900_000}      # trần khách sạn, đồng mỗi đêm
TRAN_MAC_DINH = 700_000              # các nơi đến còn lại

# Các mục phải có trong phiếu (cột A) và tên cột của bảng khoản chi
NHAN = ["Mã phiếu", "Mã NV", "Họ tên", "Phòng ban", "Nơi đến", "Từ ngày",
        "Đến ngày", "Mục đích", "Tạm ứng (đồng)"]
DINH_DANG_NGAY = "%d/%m/%Y"

# Tên loại chi phí sau khi bỏ dấu, viết thường -> tên chuẩn
LOAI = {"ve may bay": "Vé máy bay", "ve mb": "Vé máy bay",
        "ve tau xe": "Vé tàu xe", "ve tau/xe": "Vé tàu xe",
        "ve xe": "Vé tàu xe", "taxi": "Taxi", "taxi/grab": "Taxi",
        "grab": "Taxi", "khach san": "Khách sạn",
        "chi phi khac": "Chi phí khác"}
