"""Tạo danh sách tài sản cố định GIẢ LẬP của một công ty giả định (seed cố định)."""
import os
import random
from datetime import date, timedelta

import pandas as pd

rng = random.Random(2026)
# nhóm: (tên mẫu, số năm khấu hao, giá thấp nhất, giá cao nhất, số lượng)
NHOM = {
    "Nhà xưởng, văn phòng": (["Nhà kho", "Xưởng lắp ráp", "Văn phòng chi nhánh"],
                             [25, 20], 1_800_000_000, 6_500_000_000, 3),
    "Máy móc, thiết bị": (["Máy tiện CNC", "Máy ép nhựa", "Máy đóng gói",
                           "Máy cắt laser", "Máy nén khí"],
                          [10, 8, 7, 5], 90_000_000, 950_000_000, 12),
    "Phương tiện vận tải": (["Xe tải 2,5 tấn", "Xe bán tải", "Xe nâng hàng",
                             "Xe tải 5 tấn"], [10, 8, 6], 420_000_000,
                            1_250_000_000, 6),
    "Thiết bị văn phòng": (["Máy tính xách tay", "Máy in A3", "Máy chiếu",
                            "Bộ máy chủ nhỏ", "Điều hòa trung tâm"],
                           [5, 4, 3], 9_000_000, 72_000_000, 15),
    "Phần mềm": (["Phần mềm kế toán", "Phần mềm quản lý kho",
                  "Phần mềm bán hàng"], [3], 28_000_000, 160_000_000, 4),
}
CHI_NHANH = ["Bình Dương", "Đồng Nai", "Long An", "Hà Nội", "Đà Nẵng"]
dong = []
stt = 0
for nhom, (ten, nam, thap, cao, sl) in NHOM.items():
    for _ in range(sl):
        stt += 1
        ngay = date(2019, 1, 1) + timedelta(days=rng.randint(0, 2900))
        gia = round(rng.uniform(thap, cao) / 1000) * 1000   # tròn nghìn
        dong.append({"ma": f"TS{stt:03d}", "ten": f"{rng.choice(ten)} - "
                     f"{rng.choice(CHI_NHANH)}", "nhom": nhom, "ngay": ngay,
                     "gia": gia, "nam": rng.choice(nam), "tl": None})
# Cài sẵn các tình huống hay gặp
dong[20]["ngay"] = date(2026, 12, 15)     # mua giữa tháng 12
dong[21].update(ngay=date(2026, 3, 18), gia=45_600_000, nam=3,
                ten="Máy in A3 - Đồng Nai")  # mua giữa tháng 3
dong[22]["ngay"] = date(2026, 6, 30)      # mua ngày cuối tháng
for i, ngay_tl in [(5, date(2026, 5, 12)), (18, date(2026, 9, 3)),
                   (30, date(2026, 11, 25))]:
    dong[i]["ngay"] = min(dong[i]["ngay"], date(2024, 12, 31))
    dong[i]["tl"] = ngay_tl


def tien(v):
    return f"{v:,}".replace(",", ".")      # 1250000000 -> 1.250.000.000


bang = pd.DataFrame([{
    "Mã TS": d["ma"], "Tên tài sản": d["ten"], "Nhóm": d["nhom"],
    "Ngày đưa vào sử dụng": d["ngay"].strftime("%d/%m/%Y"),
    "Nguyên giá (đồng)": tien(d["gia"]), "Thời gian khấu hao (năm)": d["nam"],
    "Ngày thanh lý": d["tl"].strftime("%d/%m/%Y") if d["tl"] else "",
} for d in dong])
os.makedirs("du_lieu", exist_ok=True)
bang.to_csv("du_lieu/ds_tai_san_2026.csv", index=False, encoding="utf-8-sig")

tong = sum(d["gia"] for d in dong)
print("Danh sách tài sản giả lập, seed 2026, công ty giả định")
print(f"Số tài sản: {len(dong)} ở {len(NHOM)} nhóm")
print(f"Tổng nguyên giá: {tien(tong)} đồng")
print(f"Đưa vào sử dụng trong năm 2026: "
      f"{sum(d['ngay'].year == 2026 for d in dong)} tài sản")
print(f"Có ngày thanh lý trong năm 2026: {sum(bool(d['tl']) for d in dong)}")
print(f"Nguyên giá dưới 30 triệu đồng: "
      f"{sum(d['gia'] < 30_000_000 for d in dong)} tài sản")
print(f"Nguyên giá không chia hết cho số tháng: "
      f"{sum(d['gia'] % (d['nam'] * 12) != 0 for d in dong)} tài sản")
print("Đã ghi: du_lieu/ds_tai_san_2026.csv")
