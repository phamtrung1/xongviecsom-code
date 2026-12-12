"""Tạo file công nợ khách hàng giả lập, CHƯA định dạng gì (dữ liệu tổng hợp)."""
import datetime as dt
import random

import pandas as pd

random.seed(2026)
NGAY_BC = dt.date(2026, 11, 30)          # ngày chốt báo cáo (cố định)
KHACH = [
    ("Công ty TNHH Minh Phát", "Đà Nẵng"), ("Cửa hàng Hoa Sen", "Cần Thơ"),
    ("Công ty CP Bảo Long", "Hà Nội"), ("Siêu thị Tân Tiến", "Hải Phòng"),
    ("Công ty TNHH An Khang", "TP. Hồ Chí Minh"), ("Đại lý Thiên Ân", "Huế"),
    ("Công ty CP Việt Tín", "Bình Dương"), ("Nhà thuốc Phúc Lộc", "Nghệ An"),
    ("Công ty TNHH Gia Hưng", "Đồng Nai"), ("Cửa hàng Mai Anh", "Khánh Hòa"),
    ("Công ty CP Đại Thành", "Hà Nội"), ("Xưởng may Hoàng Yến", "Long An"),
]

dong = []
for i in range(1, 181):
    ten, tinh = random.choice(KHACH)
    lap = dt.date(2026, 8, 1) + dt.timedelta(days=random.randint(0, 115))
    han = lap + dt.timedelta(days=random.choice([15, 30, 45]))
    tien = random.randint(20, 900) * 100_000          # 2 triệu – 90 triệu
    kieu = random.random()
    if kieu < 0.40:
        thu = tien                                    # thu đủ
    elif kieu < 0.70:
        thu = round(tien * random.uniform(0.3, 0.8), -4)   # thu một phần
    else:
        thu = 0
    thu = int(thu)
    no = tien - thu
    qua_han = max(0, (NGAY_BC - han).days) if no > 0 else 0
    dong.append({
        "Mã HĐ": f"HD{2600 + i}", "Ngày lập": lap, "Khách hàng": ten,
        "Tỉnh/thành": tinh, "Hạn thanh toán": han, "Số tiền": tien,
        "Đã thu": thu, "Còn nợ": no, "Tỷ lệ đã thu": round(thu / tien, 4),
        "Quá hạn (ngày)": qua_han,
        "Trạng thái": "Đã thu đủ" if no == 0 else "Còn nợ",
    })

bang = pd.DataFrame(dong).sort_values(["Hạn thanh toán", "Mã HĐ"])
bang.to_excel("cong_no_T11_2026.xlsx", index=False)

con_no = bang[bang["Còn nợ"] > 0]
print("Đã tạo cong_no_T11_2026.xlsx (dữ liệu giả lập, seed 2026)")
print(f"Ngày chốt báo cáo : {NGAY_BC:%d/%m/%Y}")
print(f"Số hóa đơn        : {len(bang)}")
print(f"Đã thu đủ         : {(bang['Còn nợ'] == 0).sum()}")
print(f"Còn nợ            : {len(con_no)} hóa đơn")
print(f"Tổng còn nợ       : {con_no['Còn nợ'].sum():,} đồng".replace(",", "."))
print(f"Quá hạn 1-30 ngày : {con_no['Quá hạn (ngày)'].between(1, 30).sum()}")
print(f"Quá hạn trên 30   : {(con_no['Quá hạn (ngày)'] > 30).sum()}")
