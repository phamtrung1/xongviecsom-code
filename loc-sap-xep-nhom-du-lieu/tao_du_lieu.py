"""Tạo sổ đề nghị thanh toán chi phí GIẢ LẬP của một công ty giả định,
quý 3/2026 (01/07 đến 30/09/2026), ghi ra file Excel.

Dữ liệu tổng hợp (tên người là tên giả), seed cố định 73, nên chạy lại
lúc nào cũng ra đúng các con số. Cố tình cài vài lỗi nhập liệu hay gặp:
tên phòng ban viết thường, thừa dấu cách cuối, và ô phòng ban bỏ trống.
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

rd = random.Random(73)
NHAN_VIEN = {
    "Kinh doanh": ["Nguyễn Thị Ánh", "Đặng Văn Bình", "Trần Quốc Dũng",
                   "Lê Thị Hằng", "Ông Văn Phát"],
    "Kỹ thuật": ["Đỗ Minh Khoa", "Phạm Văn Lực", "Hồ Thị Ngân",
                 "Vương Đức Toàn"],
    "Hành chính": ["Âu Thị Diệp", "Bùi Thị Giang", "Lý Văn Hưng"],
    "Kế toán": ["Đinh Thị Oanh", "Cao Thị Quyên", "Mạc Văn Sang"],
    "Kho vận": ["Ân Văn Đạt", "Tống Văn Hải", "Yên Thị Uyên"],
}
NOI = ["Hà Nội", "TP.HCM", "Đà Nẵng", "Hải Phòng", "Cần Thơ"]
# loại chi phí: (khoảng tiền, nghìn đồng), các diễn giải mẫu
LOAI = {
    "Đi lại": ((150, 4_800), ["Taxi gặp khách hàng", "Vé máy bay công tác",
                              "Xăng xe đi giao hàng", "Vé tàu công tác"]),
    "Lưu trú": ((450, 2_600), ["Khách sạn công tác", "Nhà nghỉ đi lắp đặt"]),
    "Tiếp khách": ((300, 9_500), ["Tiếp khách hàng dự án",
                                  "Ăn trưa cùng đối tác"]),
    "Văn phòng phẩm": ((40, 1_900), ["Mua giấy in, bút", "Mực máy in",
                                     "Sổ, kẹp hồ sơ"]),
    "Sửa chữa": ((200, 7_500), ["Sửa máy in tầng 2", "Thay ắc quy xe tải",
                                "Sửa điều hòa phòng họp", "Bảo dưỡng máy in"]),
}
HAY_DUNG = {  # loại chi phí hay gặp ở từng phòng (trọng số)
    "Kinh doanh": [5, 2, 5, 1, 0], "Kỹ thuật": [3, 3, 1, 1, 3],
    "Hành chính": [1, 0, 1, 5, 4], "Kế toán": [1, 1, 1, 3, 0],
    "Kho vận": [4, 1, 0, 1, 3],
}
SO_PHIEU = {"Kinh doanh": 190, "Kỹ thuật": 140, "Hành chính": 100,
            "Kế toán": 60, "Kho vận": 110}

dong = []
for phong, so in SO_PHIEU.items():
    for _ in range(so):
        loai = rd.choices(list(LOAI), weights=HAY_DUNG[phong])[0]
        (thap, cao), dien_giai = LOAI[loai]
        tien = round(rd.uniform(thap, cao) * rd.choice([1, 1, 1, 1.6])) * 1000
        dong.append({
            "Ngày": date(2026, 7, 1) + timedelta(days=rd.randint(0, 91)),
            "Phòng ban": phong,
            "Nhân viên": rd.choice(NHAN_VIEN[phong]),
            "Loại chi phí": loai,
            "Diễn giải": rd.choice(dien_giai),
            "Nơi phát sinh": rd.choices(NOI, weights=[5, 4, 2, 1, 1])[0],
            "Số tiền": tien,
            "Trạng thái": rd.choices(["Đã duyệt", "Chờ duyệt", "Từ chối"],
                                     weights=[80, 14, 6])[0],
        })
dong.sort(key=lambda d: d["Ngày"])
for i, d in enumerate(dong, 1):
    d["Số phiếu"] = f"DN{i:04d}"

# Lỗi nhập liệu cài sẵn (chọn các dòng không trùng nhau)
kd = [i for i, d in enumerate(dong) if d["Phòng ban"] == "Kinh doanh"]
chon = rd.sample(kd, 12)
for i in chon[:5]:
    dong[i]["Phòng ban"] = "kinh doanh"        # viết thường
for i in chon[5:9]:
    dong[i]["Phòng ban"] = "Kinh doanh "       # thừa dấu cách cuối
for i in chon[9:]:
    dong[i]["Phòng ban"] = None                # quên điền phòng ban

cot = ["Số phiếu", "Ngày", "Phòng ban", "Nhân viên", "Loại chi phí",
       "Diễn giải", "Nơi phát sinh", "Số tiền", "Trạng thái"]
df = pd.DataFrame(dong)[cot]
Path("du_lieu").mkdir(exist_ok=True)
df.to_excel("du_lieu/de_nghi_thanh_toan_Q3_2026.xlsx", index=False)

# Bản CSV "xuất từ phần mềm khác": số tiền là chữ, có dấu chấm ngăn cách
ban_csv = df.copy()
ban_csv["Ngày"] = pd.to_datetime(df["Ngày"]).dt.strftime("%d/%m/%Y")
ban_csv["Số tiền"] = df["Số tiền"].map(lambda x: f"{x:,}".replace(",", "."))
ban_csv.to_csv("du_lieu/de_nghi_xuat_phan_mem.csv", index=False)

so = lambda x: f"{x:,}".replace(",", ".")
print("Đã tạo du_lieu/de_nghi_thanh_toan_Q3_2026.xlsx")
print("  và bản CSV du_lieu/de_nghi_xuat_phan_mem.csv (cùng dữ liệu)")
print("(dữ liệu giả lập, công ty giả định, tên người là tên giả, seed 73)")
print(f"{len(df)} phiếu đề nghị thanh toán, 01/07 đến 30/09/2026")
print(f"{df['Nhân viên'].nunique()} nhân viên, 5 phòng ban, "
      f"tổng {so(int(df['Số tiền'].sum()))} đồng")
print("Lỗi nhập liệu cài sẵn ở cột Phòng ban:")
print("  'kinh doanh' viết thường     : 5 dòng")
print("  'Kinh doanh ' thừa dấu cách  : 4 dòng")
print("  Để trống                     : 3 dòng")
