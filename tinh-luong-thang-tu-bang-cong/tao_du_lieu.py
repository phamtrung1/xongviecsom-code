"""Tạo dữ liệu mẫu tháng 11/2026 cho một công ty giả định (seed cố định).

Ba file trong du_lieu/: bảng công (Excel), hồ sơ lương (Excel), tạm ứng (CSV).
Dữ liệu tổng hợp, tên người là tên giả, không lấy từ người hay công ty thật.
"""
import csv
import random
from pathlib import Path

from openpyxl import Workbook

random.seed(1126)
CONG_CHUAN = 21                    # số ngày thứ Hai–thứ Sáu của tháng 11/2026
HO = ["Nguyễn", "Lê", "Phạm", "Vũ", "Bùi", "Đỗ", "Hà", "Ngô", "Quách", "Lý"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Đức", "Ngọc", "Hoài", "Thanh"]
TEN = ["An", "Duy", "Giang", "Hạnh", "Khánh", "Linh", "Nam", "Oanh",
       "Quân", "Tâm", "Uyên", "Vinh", "Yến", "Trang"]
PHONG = ["Kế toán", "Kho", "Bán hàng", "Hành chính", "Xưởng may"]


def ghi_xlsx(duong_dan, ten_sheet, tieu_de, cac_dong, dinh_dang=None):
    wb = Workbook()
    ws = wb.active
    ws.title = ten_sheet
    ws.append(tieu_de)
    for d in cac_dong:
        ws.append(d)
    if dinh_dang:
        for hang in ws.iter_rows(min_row=2, min_col=dinh_dang):
            for o in hang:
                o.number_format = "#,##0"
    wb.save(duong_dan)


nv, da_dung = [], set()
for i in range(1, 32):
    while (ten := f"{random.choice(HO)} {random.choice(DEM)} "
                  f"{random.choice(TEN)}") in da_dung:
        pass
    da_dung.add(ten)
    khong_luong = random.choice([0] * 7 + [0.5, 1, 2])
    phep = random.choice([0] * 5 + [0.5, 1, 1, 2])
    nv.append({"ma": f"NV{i:03d}", "ten": ten, "phong": random.choice(PHONG),
               "luong": random.randint(15, 50) * 500_000,
               "trach_nhiem": random.choice([0, 0, 0, 0, 1_000_000, 2_000_000]),
               "xang_xe": random.choice([300_000, 500_000]),
               "phep": phep, "khong_luong": khong_luong,
               "di_lam": CONG_CHUAN - phep - khong_luong,
               "muon": random.choice([0, 0, 0, 0, 1, 1, 2, 3, 4])})

# Những "bẫy" cài sẵn, hay gặp khi gộp file ngoài đời
nv[18].update(phep=1, khong_luong=0.5, di_lam="19,5")   # NV019: số lưu dạng chữ
nv[23].update(phep=1, khong_luong=0, di_lam=26)         # NV024: gõ 26 thay vì 20
nv[30].update(phep=0, khong_luong=0, di_lam=11, muon=0)  # NV031: mới vào 16/11
ma_cong = {"NV007": " NV007", "NV015": "nv015"}          # mã gõ lệch trong bảng công

Path("du_lieu").mkdir(exist_ok=True)
cong = [[ma_cong.get(n["ma"], n["ma"]), n["ten"], n["di_lam"], n["phep"],
         n["khong_luong"], n["muon"]] for n in nv if n["ma"] != "NV028"]
ghi_xlsx("du_lieu/bang_cong_T11_2026.xlsx", "Bảng công",
         ["Mã NV", "Họ tên", "Ngày đi làm", "Nghỉ phép", "Nghỉ không lương",
          "Lần đi muộn"], cong)
ho_so = [[n["ma"], n["ten"], n["phong"], n["luong"], n["trach_nhiem"],
          n["xang_xe"], n["luong"]] for n in nv[:30]]     # NV031 chưa có hồ sơ
ghi_xlsx("du_lieu/ho_so_luong.xlsx", "Hồ sơ lương",
         ["Mã NV", "Họ tên", "Phòng ban", "Lương chính", "Phụ cấp trách nhiệm",
          "Phụ cấp xăng xe", "Lương đóng BH"], ho_so, dinh_dang=4)

tam_ung = []
for n in random.sample(nv[:27], 9):
    for _ in range(random.choice([1, 1, 2])):
        tam_ung.append([n["ma"], f"{random.randint(3, 20):02d}/11/2026",
                        random.choice([1, 2, 3, 5]) * 500_000])
tam_ung.append(["NV028", "03/11/2026", 2_000_000])        # đã nghỉ việc 31/10
tam_ung.sort(key=lambda d: (d[1][3:5], d[1][:2], d[0]))
with open("du_lieu/tam_ung_T11_2026.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    csv.writer(f).writerows([["Mã NV", "Ngày", "Số tiền"]] + tam_ung)

with open("xem_bang_cong.csv", "w", newline="", encoding="utf-8") as f:
    xem = [[f"{v:g}".replace(".", ",") if isinstance(v, float) else v
            for v in cong[i]] for i in (0, 1, 2, 6, 14, 18, 23)]  # 3 đầu + 4 bẫy
    csv.writer(f).writerows([["Mã NV", "Họ tên", "Đi làm", "Phép",
                              "Không lương", "Đi muộn"]] + xem)

print("Đã tạo 3 file trong du_lieu/ (dữ liệu giả lập, seed 1126):")
print(f"  bang_cong_T11_2026.xlsx  {len(cong)} dòng, công chuẩn {CONG_CHUAN}")
print(f"  ho_so_luong.xlsx         {len(ho_so)} dòng, "
      f"{len({n['phong'] for n in nv})} phòng ban")
print(f"  tam_ung_T11_2026.csv     {len(tam_ung)} khoản tạm ứng")
print("Bẫy cài sẵn:")
print("  Mã NV gõ lệch trong bảng công: ' NV007' và 'nv015'")
print("  NV019: ô Ngày đi làm là chữ '19,5', không phải số")
print("  NV024: Ngày đi làm gõ 26 (đúng ra là 20)")
print("  NV028: nghỉ việc 31/10, còn hồ sơ và 1 khoản tạm ứng")
print("  NV031: mới vào làm 16/11, chưa có hồ sơ lương")
