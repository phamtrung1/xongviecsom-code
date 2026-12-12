"""Tạo sổ theo dõi hồ sơ giả lập (seed cố định) của một công ty giả định."""
import csv
import os
import random
from datetime import date, timedelta

from lich_nghi import la_ngay_lam_viec

rd = random.Random(2027)
BAO_CAO = date(2027, 5, 31)
LOAI = {"Đề nghị thanh toán": 3, "Tạm ứng": 2, "Hợp đồng mua hàng": 5}
BO_PHAN = ["Kế toán", "Mua hàng", "Kho vận", "Nhân sự"]

dong = []
for i in range(1, 49):
    nhan = date(2027, 4, 19) + timedelta(days=rd.randint(0, 39))
    loai = rd.choice(list(LOAI))
    xong = nhan + timedelta(days=rd.randint(1, 10))
    while not la_ngay_lam_viec(xong):          # không ai xong việc ngày nghỉ
        xong += timedelta(days=1)
    dong.append({"Mã hồ sơ": "", "Bộ phận": rd.choice(BO_PHAN),
                 "Loại": loai, "Ngày nhận": nhan,
                 "Ngày xong": xong if xong <= BAO_CAO else None})
dong.sort(key=lambda r: r["Ngày nhận"])        # sổ ghi theo thứ tự nhận
for i, r in enumerate(dong, start=1):
    r["Mã hồ sơ"] = f"HS-{i:03d}"
dau, cuoi = dong[0]["Ngày nhận"], dong[-1]["Ngày nhận"]
ngay_nghi = sum(not la_ngay_lam_viec(r["Ngày nhận"]) for r in dong)
chua_xong = sum(r["Ngày xong"] is None for r in dong)

for r in dong:                                  # ghi ngày kiểu Việt Nam
    for cot in ("Ngày nhận", "Ngày xong"):
        r[cot] = r[cot].strftime("%d/%m/%Y") if r[cot] else ""
# Hai lỗi nhập liệu hay gặp ngoài đời
dong[7]["Ngày nhận"] = "31/04/2027"            # ngày không có thật
dong[30]["Ngày xong"] = "2027-05-20"           # gõ theo kiểu năm-tháng-ngày

os.makedirs("du_lieu", exist_ok=True)
with open("du_lieu/so_ho_so_T5_2027.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(dong[0]))
    w.writeheader()
    w.writerows(dong)

print(f"Đã tạo du_lieu/so_ho_so_T5_2027.csv: {len(dong)} hồ sơ, seed 2027")
print(f"  Ngày nhận từ {dau:%d/%m/%Y} đến {cuoi:%d/%m/%Y}")
print(f"  Nhận vào ngày nghỉ (email gửi cuối tuần, ngày lễ): {ngay_nghi}")
print(f"  Chưa xong tính đến {BAO_CAO:%d/%m/%Y}: {chua_xong}")
print(f"  Lỗi cài sẵn: {dong[7]['Mã hồ sơ']} ngày không có thật, "
      f"{dong[30]['Mã hồ sơ']} gõ kiểu năm-tháng-ngày")
