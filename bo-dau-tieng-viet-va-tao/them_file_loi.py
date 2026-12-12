"""Tạo file tháng 3 có vài dòng lỗi để xem script dừng thế nào."""
import pandas as pd

bang = pd.DataFrame({
    "Họ tên": ["Lê Thị Thu Hà", "Nguyễn", "Trần Quốc Việt", "Phạm Ngọc Lan"],
    "Số điện thoại": ["0987654321", "0912345678", "09123", None],
    "Tỉnh/thành": ["Hà Nội", "Đà Nẵng", "Cần Thơ", "Hải Phòng"],
    "Ngày đăng ký": pd.to_datetime(["2026-03-02", "2026-03-03",
                                    "2026-03-04", "2026-03-05"]),
})
bang.to_excel("du_lieu/khach_hang_T03.xlsx", index=False)
print("Đã tạo du_lieu/khach_hang_T03.xlsx: 4 dòng, trong đó 3 dòng lỗi.")
