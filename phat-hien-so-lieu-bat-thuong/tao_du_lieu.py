"""Tạo sổ chi phí GIẢ LẬP (phiếu chi) của 3 chi nhánh, 01/2025 - 11/2026.
Seed cố định: chạy lại luôn ra đúng dữ liệu này. Có cài sẵn 7 bất thường
và thưởng Tết (lệch tháng do Tết âm lịch) để kiểm tra script phát hiện."""
import json
import random
from datetime import date
from pathlib import Path

import pandas as pd

from quy_tac import vnd

rng = random.Random(2026)
THANG = pd.period_range("2025-01", "2026-11", freq="M")
CHI_NHANH = {"Cầu Giấy": 1.0, "Hải Châu": 0.85, "Thủ Đức": 1.15}
# khoản mục: (mức chi/tháng, số phiếu thấp nhất, cao nhất, biến động)
KHOAN_MUC = {
    "Tiền thuê mặt bằng": (25_000_000, 1, 1, 0.0),
    "Lương nhân viên": (66_000_000, 6, 6, 0.03),
    "Điện nước": (6_500_000, 2, 2, 0.08),
    "Vận chuyển": (12_000_000, 6, 9, 0.22),
    "Văn phòng phẩm": (1_400_000, 2, 4, 0.35),
    "Sửa chữa bảo trì": (1_800_000, 0, 2, 0.30),
    "Quảng cáo": (9_000_000, 2, 3, 0.25),
    "Tiếp khách": (1_800_000, 1, 3, 0.35),
}
DIEN_GIAI = {
    "Tiền thuê mặt bằng": ["Tiền thuê mặt bằng tháng {t}"],
    "Lương nhân viên": ["Lương tháng {t} - nhân viên {k}"],
    "Điện nước": ["Tiền điện tháng {t}", "Tiền nước tháng {t}"],
    "Vận chuyển": ["Cước giao hàng nội thành", "Phí gửi hàng đi tỉnh",
                   "Thuê xe chở hàng về kho"],
    "Văn phòng phẩm": ["Giấy in, bút, sổ", "Mực in", "Bìa hồ sơ, kẹp giấy"],
    "Sửa chữa bảo trì": ["Bảo trì máy lạnh", "Sửa ổ điện, bóng đèn",
                         "Sửa cửa cuốn"],
    "Quảng cáo": ["In tờ rơi khuyến mãi", "Quảng cáo trên mạng xã hội",
                  "Băng rôn, biển giới thiệu"],
    "Tiếp khách": ["Tiếp khách hàng", "Nước uống tiếp khách"],
}


def chia(tong, n):
    """Chia một khoản tổng thành n phiếu, làm tròn đến nghìn đồng."""
    w = [rng.uniform(0.6, 1.4) for _ in range(n)]
    return [round(tong * x / sum(w), -3) for x in w]


dong = []
for thang in THANG:
    for cn, he_so in CHI_NHANH.items():
        for km, (muc, a, b, bien) in KHOAN_MUC.items():
            tong = muc * he_so * rng.uniform(1 - bien, 1 + bien)
            if km == "Tiền thuê mặt bằng" and thang.year == 2026:
                tong *= 1.08                       # tăng giá thuê 8% từ 2026
            if km == "Điện nước" and thang.month in (5, 6, 7, 8):
                tong *= 1.2                        # mùa nóng: điện tăng nhẹ
            n = rng.randint(a, b)
            mau = DIEN_GIAI[km]
            for i, tien in enumerate(chia(tong, n) if n else []):
                dong.append({"thang": thang, "Chi nhánh": cn, "Khoản mục": km,
                             "Diễn giải": mau[i % len(mau)].format(
                                 t=thang.strftime("%m/%Y"), k=i + 1),
                             "Số tiền": tien})
df = pd.DataFrame(dong)


def chon(t, cn, km):
    return (df["thang"] == pd.Period(t, "M")) & (df["Chi nhánh"] == cn) \
        & (df["Khoản mục"] == km)


def them(t, cn, km, dien_giai, tien):
    global df
    df = pd.concat([df, pd.DataFrame([{"thang": pd.Period(t, "M"),
                    "Chi nhánh": cn, "Khoản mục": km,
                    "Diễn giải": dien_giai, "Số tiền": tien}])],
                   ignore_index=True)


# Thưởng Tết: Tết 2025 rơi vào tháng 1, Tết 2026 rơi vào tháng 2
for t in ("2025-01", "2026-02"):
    for cn, he_so in CHI_NHANH.items():
        for k in range(6):
            them(t, cn, "Lương nhân viên", f"Thưởng Tết - nhân viên {k + 1}",
                 round(11_000_000 * he_so, -3))

dap_an = []
# A. Gõ thừa một số 0 ở phiếu văn phòng phẩm lớn nhất
m = chon("2026-03", "Thủ Đức", "Văn phòng phẩm")
i = df[m]["Số tiền"].idxmax()
df.loc[i, "Số tiền"] *= 10
dap_an.append(["03/2026", "Thủ Đức", "Văn phòng phẩm", "gõ thừa số 0"])
# C. Điện nước tăng thật: máy lạnh hỏng chạy liên tục, rò nước
m = chon("2026-07", "Hải Châu", "Điện nước")
df.loc[m, "Số tiền"] = (df.loc[m, "Số tiền"] * 2.4).round(-3)
dap_an.append(["07/2026", "Hải Châu", "Điện nước", "tăng thật"])
# D. Sửa chữa lớn có thật
them("2026-08", "Cầu Giấy", "Sửa chữa bảo trì",
     "Thay máy nén máy lạnh tầng 2", 18_500_000)
dap_an.append(["08/2026", "Cầu Giấy", "Sửa chữa bảo trì", "tăng thật"])
# E. Nhiều phiếu tiếp khách nhỏ cộng dồn
for k in range(11):
    them("2026-09", "Thủ Đức", "Tiếp khách", "Tiếp khách hàng",
         rng.randrange(700, 1250) * 1000)
dap_an.append(["09/2026", "Thủ Đức", "Tiếp khách", "nhiều phiếu nhỏ"])
# F. Quên hạch toán tiền thuê mặt bằng (giảm bất thường)
df = df[~chon("2026-10", "Hải Châu", "Tiền thuê mặt bằng")]
dap_an.append(["10/2026", "Hải Châu", "Tiền thuê mặt bằng", "thiếu phiếu"])
# G. Chạy quảng cáo dịp cuối năm
them("2026-11", "Cầu Giấy", "Quảng cáo", "Quảng cáo khuyến mãi cuối năm",
     12_000_000)
them("2026-11", "Cầu Giấy", "Quảng cáo", "In băng rôn khuyến mãi", 6_400_000)
dap_an.append(["11/2026", "Cầu Giấy", "Quảng cáo", "tăng thật"])

# Gán ngày và số phiếu (đánh số theo thứ tự ngày trong từng tháng)
df["Ngày"] = [date(t.year, t.month, rng.randint(1, t.days_in_month))
              for t in df["thang"]]
df = df.sort_values(["Ngày", "Chi nhánh", "Khoản mục"], kind="stable")
df["Số phiếu"] = [f"PC{t.strftime('%y%m')}-{k + 1:03d}" for t, k in
                  zip(df["thang"], df.groupby("thang").cumcount())]

# B. Bảng kê vận chuyển tháng 5/2026 bị nhập hai lần (trùng số phiếu)
m = chon("2026-05", "Cầu Giấy", "Vận chuyển")
df = pd.concat([df, df[m]]).sort_values(["Ngày", "Số phiếu"], kind="stable")
dap_an.insert(1, ["05/2026", "Cầu Giấy", "Vận chuyển", "nhập hai lần"])

Path("du_lieu").mkdir(exist_ok=True)
cot = ["Ngày", "Số phiếu", "Chi nhánh", "Khoản mục", "Diễn giải", "Số tiền"]
ra = df[cot].copy()
ra["Ngày"] = pd.to_datetime(ra["Ngày"])
ra.to_excel("du_lieu/so_chi_phi_2025_2026.xlsx", index=False)
json.dump(dap_an, open("du_lieu/dap_an.json", "w", encoding="utf-8"),
          ensure_ascii=False)

print("Sổ chi phí giả lập: du_lieu/so_chi_phi_2025_2026.xlsx")
print(f"  {vnd(len(ra))} phiếu chi · {len(CHI_NHANH)} chi nhánh · "
      f"{len(KHOAN_MUC)} khoản mục · {THANG[0].strftime('%m/%Y')} - "
      f"{THANG[-1].strftime('%m/%Y')}")
print(f"  Tổng chi: {vnd(ra['Số tiền'].sum())} đồng")
print("Cài sẵn để kiểm tra (đáp án lưu riêng, script phát hiện không đọc):")
for t, cn, km, loai in dap_an:
    print(f"  {t}  {cn:<9}{km:<20}{loai}")
print("  Thưởng Tết: 01/2025 và 02/2026 (Tết âm lịch lệch tháng)")
print("Biến động bình thường: vận chuyển ±22%, văn phòng phẩm ±35%,")
print("  điện tăng 20% mùa nóng, tiền thuê tăng 8% từ 01/2026")
