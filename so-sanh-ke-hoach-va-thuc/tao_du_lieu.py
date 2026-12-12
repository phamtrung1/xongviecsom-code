"""Tạo dữ liệu GIẢ LẬP: kế hoạch ngân sách năm 2026 và sổ chi thực tế.

Công ty giả định, 6 phòng ban. Dữ liệu tổng hợp, seed cố định 2026 nên chạy
lại lúc nào cũng ra đúng các con số. Cố tình cài sẵn những tình huống hay gặp
trong sổ chi thật: tên phòng ban viết lệch, hoàn chi số âm, chi tháng 10 ngoài
kỳ, khoản mục chưa có trong kế hoạch.
"""
import calendar
import random
from datetime import date
from pathlib import Path

import pandas as pd

from dinh_dang import so

rd = random.Random(2026)
PHONG = {
    "Kinh doanh": ["Công tác phí", "Tiếp khách", "Quảng cáo",
                   "Văn phòng phẩm", "Đào tạo"],
    "Marketing": ["Quảng cáo", "Công tác phí", "Sự kiện",
                  "Văn phòng phẩm", "Đào tạo"],
    "Kế toán": ["Văn phòng phẩm", "Đào tạo", "Phần mềm",
                "Công tác phí", "Dịch vụ ngoài"],
    "Hành chính": ["Văn phòng phẩm", "Sửa chữa bảo trì", "Tiếp khách",
                   "Điện nước", "Dịch vụ ngoài"],
    "Kho vận": ["Nhiên liệu", "Sửa chữa bảo trì", "Văn phòng phẩm",
                "Bao bì đóng gói", "Đào tạo"],
    "Kỹ thuật": ["Phần mềm", "Sửa chữa bảo trì", "Đào tạo",
                 "Công tác phí", "Dịch vụ ngoài"],
}
# Mức kế hoạch một tháng (triệu đồng): từ - đến
MUC_TIEN = {"Quảng cáo": (30, 90), "Sự kiện": (10, 40),
            "Nhiên liệu": (25, 60)}
MAC_DINH = (3, 30)
# Thực hiện / kế hoạch cố tình cài; các cặp còn lại ngẫu nhiên 0,78-1,02
HE_SO = {("Marketing", "Quảng cáo"): 1.34,
         ("Kho vận", "Sửa chữa bảo trì"): 1.17,
         ("Kinh doanh", "Công tác phí"): 1.08,
         ("Hành chính", "Tiếp khách"): 1.12,
         ("Kỹ thuật", "Phần mềm"): 1.04,
         ("Kinh doanh", "Quảng cáo"): 1.015}
NGOAI_KE_HOACH = [("Kỹ thuật", "Tiếp khách"), ("Kế toán", "Sự kiện")]

# 1) KẾ HOẠCH: mỗi phòng ban, khoản mục, tháng một dòng
ke_hoach, goc = [], {}
for ph, ds in PHONG.items():
    for mc in ds:
        lo, hi = MUC_TIEN.get(mc, MAC_DINH)
        goc[(ph, mc)] = rd.randrange(lo * 10, hi * 10) * 100_000
for (ph, mc), co_so in goc.items():
    for th in range(1, 13):
        he = 1.2 if th % 3 == 0 else 1.0           # cuối quý chi nhiều hơn
        ke_hoach.append((ph, mc, th, round(co_so * he / 100_000) * 100_000))
kh = pd.DataFrame(ke_hoach, columns=["Phòng ban", "Khoản mục", "Tháng",
                                     "Kế hoạch (đồng)"])

# 2) SỔ CHI: tách số thực hiện từng tháng thành vài chứng từ
chi = []                                           # (ngày, phòng, mục, tiền)


def them_chung_tu(ph, mc, th, tong):
    k = rd.randint(2, 5)
    w = [rd.random() + 0.3 for _ in range(k)]
    phan = [round(tong * x / sum(w) / 10_000) * 10_000 for x in w[:-1]]
    phan.append(tong - sum(phan))
    for tien in phan:
        ngay = date(2026, th, rd.randint(1, calendar.monthrange(2026, th)[1]))
        chi.append((ngay, ph, mc, tien))


for (ph, mc), co_so in goc.items():
    he = HE_SO.get((ph, mc), rd.uniform(0.78, 1.02))
    for th in range(1, 10):
        ke = kh[(kh["Phòng ban"] == ph) & (kh["Khoản mục"] == mc)
                & (kh["Tháng"] == th)]["Kế hoạch (đồng)"].iloc[0]
        them_chung_tu(ph, mc, th, round(ke * he * rd.uniform(0.9, 1.1)
                                        / 10_000) * 10_000)
n_thang9 = len(chi)
for ph, mc in NGOAI_KE_HOACH:                      # chi chưa có kế hoạch
    for th in rd.sample(range(1, 10), 3):
        chi.append((date(2026, th, rd.randint(1, 28)), ph, mc,
                    rd.randrange(3, 12) * 1_000_000))
n_ngoai = len(NGOAI_KE_HOACH) * 3
for i in rd.sample(range(n_thang9), 6):            # hoàn chi: số âm
    ngay, ph, mc, tien = chi[i]
    chi.append((date(2026, ngay.month, min(ngay.day + rd.randint(1, 5), 28)),
                ph, mc, -round(tien / 5 / 10_000) * 10_000))
for (ph, mc), co_so in goc.items():                # chi tháng 10, ngoài kỳ
    chi.append((date(2026, 10, rd.randint(1, 28)), ph, mc,
                round(co_so * 0.4 / 10_000) * 10_000))
chi.sort(key=lambda r: r[0])

# 3) Làm bẩn tên phòng ban như khi nhiều người cùng nhập tay
BIEN_THE = [str.lower, str.upper, lambda s: " " + s,
            lambda s: s + " ", lambda s: s.replace(" ", "  ")]
dong, n_lech = [], 0
for i, (ngay, ph, mc, tien) in enumerate(chi, 1):
    ten = ph
    if ph == "Kinh doanh" and rd.random() < 0.06:
        ten = "P. Kinh doanh"
    elif rd.random() < 0.05:
        ten = rd.choice(BIEN_THE)(ph)
    n_lech += ten != ph
    dong.append((f"PC{i:05d}", ngay.strftime("%d/%m/%Y"), ten, mc,
                 ("-" if tien < 0 else "") + so(abs(tien))))
th_ = pd.DataFrame(dong, columns=["Số chứng từ", "Ngày", "Phòng",
                                  "Khoản mục", "Số tiền"])

Path("du_lieu").mkdir(exist_ok=True)
kh.to_csv("du_lieu/ke_hoach_2026.csv", index=False, encoding="utf-8-sig")
th_.to_csv("du_lieu/thuc_hien_2026.csv", index=False, encoding="utf-8-sig")

# 4) Trích vài dòng minh họa (CSV không BOM) cho hình trong video
lech = th_[~th_["Phòng"].isin(PHONG)]
hoan = th_[th_["Số tiền"].str.startswith("-")]
binh_thuong = th_[th_["Phòng"].isin(PHONG) & ~th_["Số tiền"].str.startswith("-")]
mau = pd.concat([lech.head(3), hoan.head(1), binh_thuong.head(2)]).sort_index()
mau.to_csv("so_chi_xem.csv", index=False)

print(f"Đã tạo du_lieu/ke_hoach_2026.csv: {len(kh)} dòng")
print(f"  {len(PHONG)} phòng ban, {len(goc)} cặp phòng ban - khoản mục, "
      "12 tháng")
print(f"Đã tạo du_lieu/thuc_hien_2026.csv: {len(th_)} dòng")
print(f"  từ {chi[0][0]:%d/%m/%Y} đến {chi[-1][0]:%d/%m/%Y}, "
      "số tiền dạng chữ 1.250.000")
print("Cài sẵn các tình huống hay gặp (seed cố định 2026):")
print(f"  {n_lech} dòng ghi tên phòng ban lệch (hoa thường, dấu cách)")
print(f"  6 dòng hoàn chi (số âm)")
print(f"  {len(goc)} dòng tháng 10, nằm ngoài kỳ so sánh")
print(f"  {n_ngoai} dòng thuộc khoản mục chưa có trong kế hoạch")
print("Trích 6 dòng minh họa (so_chi_xem.csv), tên phòng đặt trong nháy:")
for _, r in mau.iterrows():
    print(f"  {r['Số chứng từ']} {r['Ngày']} {repr(r['Phòng']):<16}"
          f"{r['Khoản mục']:<17}{r['Số tiền']:>12}")
