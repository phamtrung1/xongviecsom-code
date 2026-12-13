"""Tạo dữ liệu giao dịch công nợ GIẢ LẬP: 14 khách hàng, tháng 11/2026.

Dữ liệu tổng hợp (tên công ty là tên giả định), seed cố định 81, nên chạy
lại lúc nào cũng ra đúng các con số. Cố tình cài sẵn những lỗi hay gặp
khi xuất danh sách giao dịch từ phần mềm kế toán.
"""
import csv
import random
from datetime import date
from pathlib import Path

rd = random.Random(81)
KHACH = [
    "Cửa hàng Minh Châu", "Công ty TNHH Thiết bị Bảo An",
    "Siêu thị mini Hoa Mai", "Công ty CP Vật liệu Hòa Bình",
    "Nhà thuốc Thanh Tâm", "Công ty TNHH In ấn Nam Phong",
    "Cửa hàng Tạp hóa Lộc Phát", "Công ty CP Vận tải Sao Việt",
    "Xưởng may Hồng Ân", "Công ty TNHH Nội thất Tùng Lâm",
    "Đại lý Gạo Tám Thơm", "Công ty CP Công nghệ Đại Nam",
    "Quán cà phê Gió Biển", "Trường mầm non Hướng Dương",
]
MA = [f"KH{i:03d}" for i in range(1, len(KHACH) + 1)]
TEN = dict(zip(MA, KHACH))
DONG = lambda x: f"{x:,}".replace(",", ".")          # 1250000 -> 1.250.000
ngay = lambda d: date(2026, 11, d).strftime("%d/%m/%Y")

# Số dư đầu kỳ (31/10/2026): vài khách không nợ, một khách đang dư có
dau = {m: rd.choice([0, 0, rd.randrange(5, 60) * 1_000_000]) for m in MA}
dau["KH009"] = -3_500_000                   # khách đã trả trước từ kỳ trước

giao_dich = []                              # [ngày, số CT, mã KH, loại, diễn giải, tiền]
dem = {"BH": 0, "PT": 0, "TL": 0, "CK": 0}


def them(d, ma, loai, dien_giai, tien):
    tien_to = {"Bán hàng": "BH", "Thu tiền": "PT",
               "Hàng bán trả lại": "TL", "Chiết khấu thanh toán": "CK"}[loai]
    dem[tien_to] += 1
    giao_dich.append([ngay(d) if isinstance(d, int) else d,
                      f"{tien_to}{dem[tien_to]:04d}", ma, loai, dien_giai,
                      tien])


for ma in MA:
    tong_hd = 0
    for d in sorted(rd.sample(range(1, 29), rd.randint(2, 5))):
        tien = rd.randrange(6, 95) * 1_000_000 + rd.choice([0, 250_000, 500_000])
        tong_hd += tien
        them(d, ma, "Bán hàng", "Bán hàng theo đơn đặt hàng", tien)
        if rd.random() < 0.12:
            tra = rd.randrange(1, 4) * 500_000
            them(min(d + 3, 30), ma, "Hàng bán trả lại", "Khách trả lại hàng", tra)
            tong_hd -= tra
    phai_thu = dau[ma] + tong_hd
    if ma in ("KH004", "KH011"):            # trả thừa: khách trả trước
        them(26, ma, "Thu tiền", "Thu tiền chuyển khoản", phai_thu + 12_000_000)
    elif ma != "KH009" and phai_thu > 0:
        for d in sorted(rd.sample(range(5, 30), rd.randint(1, 2))):
            tien = round(phai_thu * rd.choice([0.3, 0.4, 0.5]), -3)
            them(d, ma, "Thu tiền", "Thu tiền chuyển khoản", int(tien))
    if rd.random() < 0.2 and phai_thu > 10_000_000:
        them(rd.randint(20, 29), ma, "Chiết khấu thanh toán",
             "Chiết khấu khi thanh toán sớm", 500_000)

# ---- Cài sẵn các lỗi hay gặp -------------------------------------------
n_goc = len(giao_dich)
for dong in rd.sample(giao_dich, 4):                    # 1) dòng bị xuất trùng
    giao_dich.append(list(dong))
for dong in rd.sample(giao_dich[:n_goc], 6):            # 2) mã KH viết lệch
    dong[2] = rd.choice([dong[2].lower(), f" {dong[2]} ", dong[2] + " "])
giao_dich += [                                         # 3) mã khách lạ
    [ngay(12), "BH9001", "KH099", "Bán hàng", "Bán hàng theo đơn đặt hàng",
     14_200_000],
    [ngay(19), "PT9001", "KH099", "Thu tiền", "Thu tiền chuyển khoản",
     5_000_000]]
giao_dich += [                                         # 4) ngày ngoài kỳ
    ["29/10/2026", "BH8001", "KH003", "Bán hàng", "Hóa đơn tháng trước",
     9_800_000],
    ["01/12/2026", "PT8001", "KH005", "Thu tiền", "Thu tiền chuyển khoản",
     4_000_000],
    ["03/12/2026", "BH8002", "KH008", "Bán hàng", "Hóa đơn tháng sau",
     22_000_000]]
giao_dich.append([ngay(27), "DC0001", "KH006", "Điều chỉnh",   # 5) loại lạ
                  "Điều chỉnh số dư", 1_300_000])

giao_dich.sort(key=lambda r: (r[0][6:] + r[0][3:5] + r[0][:2], r[1]))
Path("du_lieu").mkdir(exist_ok=True)
with open("du_lieu/giao_dich_T11_2026.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Ngày", "Số chứng từ", "Mã KH", "Loại giao dịch",
                "Diễn giải", "Số tiền"])
    for r in giao_dich:
        w.writerow(r[:5] + [DONG(r[5])])
with open("du_lieu/so_du_dau_ky.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Mã KH", "Tên khách hàng", "Dư nợ đầu kỳ", "Dư có đầu kỳ"])
    for m in MA:
        w.writerow([m, TEN[m], DONG(max(dau[m], 0)), DONG(max(-dau[m], 0))])

print("Đã tạo du_lieu/giao_dich_T11_2026.csv và du_lieu/so_du_dau_ky.csv")
print("(dữ liệu giả lập, tên công ty là tên giả, seed 81)")
print(f"{len(MA)} khách hàng, {len(giao_dich)} dòng giao dịch, tháng 11/2026")
print("Các vấn đề cài sẵn để kiểm tra script:")
print("  Dòng bị xuất trùng        : 4 dòng")
print("  Mã khách viết lệch        : 6 dòng (chữ thường, thừa dấu cách)")
print("  Mã khách không có trong DS: 2 dòng (KH099)")
print("  Ngày ngoài kỳ             : 3 dòng")
print("  Loại giao dịch lạ         : 1 dòng")
print("  Khách trả thừa (dư có)    : 2 khách, thêm 1 khách dư có từ đầu kỳ")
