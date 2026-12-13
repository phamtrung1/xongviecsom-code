"""Tạo dữ liệu mẫu tổng hợp (seed cố định): 2 file xuất từ 2 phần mềm khác nhau.

- ban_hang_T11_2026.xlsx : phần mềm bán hàng, số kiểu Việt (1.250.000 đ, 12,5),
  ô số và ô chữ lẫn lộn trong cùng một cột.
- nhap_kho_T11_2026.csv  : phần mềm kho cài kiểu Mỹ (31,887,750.00).
- dap_an.json            : đáp án đúng của từng ô, chỉ dùng để chấm điểm.
"""
import csv
import json
import random
from collections import Counter
from pathlib import Path

from openpyxl import Workbook

rd = random.Random(1109)
THU_MUC = Path("du_lieu")
THU_MUC.mkdir(exist_ok=True)

MAT_HANG = {  # giá mỗi kg, đồng (giả định)
    "Gạo ST25": 32_000, "Cà phê nhân": 125_500, "Hạt điều rang": 245_000,
    "Tiêu đen": 152_000, "Đường cát": 21_500, "Đậu xanh": 48_000,
}
KHACH = ["Đại lý Minh Phát", "Cửa hàng Thu Hà", "Siêu thị An Bình",
         "Công ty Hải Nam", "Tạp hóa Kim Liên", "Bếp ăn Sao Mai"]


def kieu_vn(x, le=0):
    s = f"{abs(x):,.{le}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return s


def kieu_us(x, le=2):
    return f"{abs(x):,.{le}f}"


def so_luong():
    if rd.random() < 0.45:
        return round(rd.uniform(5, 95) * 4) / 4      # 12,25 · 37,5 kg
    return rd.choice([50, 100, 150, 200, 500, 1000, 1200, 1500, 2500])


dem = Counter()
dap_an = {"ban_hang": [], "nhap_kho": []}


def o_tien(x):
    """Một ô tiền của phần mềm bán hàng: lúc là số, lúc là chữ đủ kiểu."""
    r = rd.random()
    if r < 0.30:
        dem["số thật"] += 1
        return x
    if x < 0:
        dem["số âm trong ngoặc"] += 1
        return f"({kieu_vn(x)})" if rd.random() < 0.6 else "-" + kieu_vn(x)
    kieu = rd.choices(["cham", "d", "dlien", "vnd", "nbsp", "cach"],
                      [40, 12, 6, 6, 10, 6])[0]
    dem[{"cham": "1.250.000", "d": "1.250.000 đ", "dlien": "1.250.000đ",
         "vnd": "1.250.000 VNĐ", "nbsp": "có dấu cách lạ",
         "cach": "1 250 000"}[kieu]] += 1
    s = kieu_vn(x)
    return {"cham": s, "d": s + " đ", "dlien": s + "đ", "vnd": s + " VNĐ",
            "nbsp": " " + s + " ",
            "cach": s.replace(".", " ")}[kieu]


# ---------- File 1: phần mềm bán hàng, Excel, kiểu Việt
wb = Workbook()
ws = wb.active
ws.title = "BangKe"
ws.append(["Ngày", "Số HĐ", "Khách hàng", "Mặt hàng",
           "Số lượng", "Đơn giá", "Thành tiền"])
for i in range(360):
    mh = rd.choice(list(MAT_HANG))
    sl = so_luong()
    if rd.random() < 0.06:
        sl = -sl                                       # khách trả hàng
    dg = MAT_HANG[mh]
    tt = round(sl * dg)
    o_sl = sl if rd.random() < 0.4 else ("-" if sl < 0 else "") + kieu_vn(
        sl, 2 if sl != int(sl) and sl * 4 % 2 else (1 if sl != int(sl) else 0))
    o_dg = dg if rd.random() < 0.5 else kieu_vn(dg)
    o_tt = o_tien(tt)
    hong = {}
    if i in (47, 213):                                 # 2 ô gõ tay hỏng thật
        o_tt, hong["Thành tiền"] = ("1.25.000" if i == 47 else "12.500.00o"), 1
    if i == 158:
        o_dg, hong["Đơn giá"] = "liên hệ", 1
    ws.append([f"{rd.randint(1, 30):02d}/11/2026", f"HD{11000 + i}",
               rd.choice(KHACH), mh, o_sl, o_dg, o_tt])
    dap_an["ban_hang"].append({"Số lượng": sl, "Đơn giá": dg, "Thành tiền": tt,
                               "hong": list(hong)})
wb.save(THU_MUC / "ban_hang_T11_2026.xlsx")

# ---------- File 2: phần mềm kho cài kiểu Mỹ, CSV, mọi ô đều là chữ
with open(THU_MUC / "nhap_kho_T11_2026.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Ngày", "Số phiếu", "Mặt hàng", "Số lượng", "Đơn giá",
                "Thành tiền", "Phí vận chuyển"])
    for i in range(140):
        mh = rd.choice(list(MAT_HANG))
        sl = so_luong() * rd.choice([1, 2, 4])
        dg = round(MAT_HANG[mh] * rd.uniform(0.78, 0.86) / 10) * 10
        if rd.random() < 0.05:
            sl = -sl                                   # trả lại nhà cung cấp
        tt = round(sl * dg)
        phi = rd.choice([0, 15_000, 25_000, 30_000, 45_000, 120_000])
        s_sl = ("-" if sl < 0 else "") + (kieu_us(sl, 2) if sl != int(sl)
                                          else kieu_us(sl, 0))
        w.writerow([f"{rd.randint(1, 30):02d}/11/2026", f"PN{5200 + i}", mh,
                    s_sl, kieu_us(dg), ("-" if tt < 0 else "") + kieu_us(tt),
                    kieu_us(phi, 0)])
        dap_an["nhap_kho"].append({"Số lượng": sl, "Đơn giá": dg,
                                   "Thành tiền": tt, "Phí vận chuyển": phi,
                                   "hong": []})

Path("dap_an.json").write_text(json.dumps(dap_an, ensure_ascii=False))

print("Đã tạo 2 file mẫu (dữ liệu giả lập, seed 1109):")
print(f"  ban_hang_T11_2026.xlsx : {len(dap_an['ban_hang'])} dòng, kiểu Việt")
print(f"  nhap_kho_T11_2026.csv  : {len(dap_an['nhap_kho'])} dòng, kiểu Mỹ")
print("Cột Thành tiền của file bán hàng gồm:")
for k, v in dem.most_common():
    print(f"  {k:<22}{v:>4} ô")
print("Cài sẵn 3 ô gõ tay hỏng thật: 1.25.000 · 12.500.00o · liên hệ")
