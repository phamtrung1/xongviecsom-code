"""Tạo sổ theo dõi chi phí trả trước GIẢ LẬP (seed cố định) của một công ty
giả định, có cài sẵn vài lỗi hay gặp ngoài đời."""
import csv
import random
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from lich import lich_phan_bo, ten_thang, thang_so, tien

NAM = 2026
DAU_NAM = thang_so(1, NAM)
rng = random.Random(2026)

MAU = [  # nội dung, bộ phận, số tháng có thể chọn, khoảng tiền (triệu đồng)
    ("Thuê văn phòng trả trước", "Quản lý", [6, 12], (60, 180)),
    ("Thuê kho Long Biên", "Kho vận", [6, 12], (40, 120)),
    ("Bảo hiểm vật chất xe tải", "Kho vận", [12], (8, 22)),
    ("Bảo hiểm cháy nổ kho", "Kho vận", [12], (5, 15)),
    ("Bản quyền phần mềm kế toán", "Quản lý", [12, 24], (6, 18)),
    ("Phần mềm quản lý bán hàng", "Bán hàng", [12, 24], (8, 30)),
    ("Bàn ghế văn phòng", "Quản lý", [24, 36], (15, 60)),
    ("Máy lạnh phòng họp", "Quản lý", [24, 36], (12, 40)),
    ("Laptop nhân viên kinh doanh", "Bán hàng", [24], (25, 90)),
    ("Sửa chữa mặt bằng cửa hàng", "Bán hàng", [24, 36], (80, 250)),
    ("Biển quảng cáo ngoài trời", "Bán hàng", [12], (30, 90)),
    ("Đồng phục nhân viên", "Bán hàng", [12], (10, 35)),
    ("Xe nâng tay", "Kho vận", [24, 36], (15, 45)),
    ("Kệ chứa hàng", "Kho vận", [36], (40, 150)),
    ("Tên miền và máy chủ web", "Bán hàng", [12, 24], (5, 20)),
    ("Máy in, máy photocopy", "Quản lý", [18, 24], (20, 70)),
    ("Camera an ninh kho", "Kho vận", [24], (15, 40)),
]
N_KHOAN = 30

khoan = []
for i in range(1, N_KHOAN + 1):
    noi_dung, bo_phan, cac_thang, (lo, hi) = rng.choice(MAU)
    n = rng.choice(cac_thang)
    while True:  # chỉ giữ khoản còn phân bổ trong năm 2026
        dau = rng.randint(thang_so(1, 2024), thang_so(11, NAM))
        if dau + n - 1 >= DAU_NAM:
            break
    khoan.append({"ma": f"CPTT-{i:03d}", "noi_dung": noi_dung,
                  "bo_phan": bo_phan, "n": n, "dau": dau,
                  "tien": rng.randint(lo * 1000, hi * 1000) * 1000})

# Bẫy 1: khoản đã phân bổ hết từ 10/2025 nhưng vẫn nằm trong sổ
k_het = khoan[3]
k_het.update(noi_dung="Bảo hiểm vật chất xe tải", bo_phan="Kho vận", n=12,
             dau=thang_so(11, 2024), tien=14_760_000)

for k in khoan:
    lich = lich_phan_bo(k["tien"], k["n"], k["dau"])
    k["luy_ke"] = sum(v for t, v in lich.items() if t < DAU_NAM)
    k["moi_thang"] = k["tien"] // k["n"]
    k["ngay_ct"] = date(k["dau"] // 12, k["dau"] % 12 + 1, rng.randint(1, 28))

cu = [k for k in khoan if k["dau"] <= DAU_NAM - 3 and k is not k_het]
# Bẫy 2: sổ cũ quên phân bổ một tháng của năm trước
k_thieu = rng.choice(cu)
k_thieu["luy_ke"] -= k_thieu["moi_thang"]
# Bẫy 3: sổ cũ gõ đảo hai chữ số (hàng triệu và hàng trăm nghìn)
doi_duoc = lambda v: str(v)[-7] != str(v)[-6]   # hai chữ số phải khác nhau
k_dao = rng.choice([k for k in cu if k is not k_thieu and doi_duoc(k["luy_ke"])])
s = str(k_dao["luy_ke"])
j = len(s) - 7
k_dao["luy_ke"] = int(s[:j] + s[j + 1] + s[j] + s[j + 2:])
# Bẫy 4: bắt đầu phân bổ 3 tháng sau ngày chứng từ (quên bắt đầu)
k_tre = rng.choice([k for k in khoan if k["dau"] >= DAU_NAM + 3])
k_tre["ngay_ct"] = date((k_tre["dau"] - 3) // 12, (k_tre["dau"] - 3) % 12 + 1, 18)
# Bẫy 5: ô số tiền lưu dạng chữ
k_chu = rng.choice([k for k in khoan if k not in (k_het, k_thieu, k_dao, k_tre)])

Path("du_lieu").mkdir(exist_ok=True)
wb = Workbook()
ws = wb.active
ws.title = "Chi phí trả trước"
ws.append(["Mã khoản", "Nội dung", "Bộ phận", "Ngày chứng từ", "Số tiền",
           "Số tháng PB", "Tháng bắt đầu PB", f"Lũy kế PB đến 31/12/{NAM - 1}"])
for c in ws[1]:
    c.font = Font(bold=True)
for k in khoan:
    so_tien = tien(k["tien"]) if k is k_chu else k["tien"]
    ws.append([k["ma"], k["noi_dung"], k["bo_phan"], k["ngay_ct"], so_tien,
               k["n"], ten_thang(k["dau"]), k["luy_ke"] or None])
    ws.cell(ws.max_row, 4).number_format = "DD/MM/YYYY"
    for col in (5, 8):
        ws.cell(ws.max_row, col).number_format = "#,##0"
FILE = "du_lieu/so_theo_doi_cptt.xlsx"
wb.save(FILE)

# Bản xem trước 6 dòng đầu (CSV) cho video, giữ nguyên cách hiển thị
with open("so_theo_doi_xem.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã khoản", "Nội dung", "Ngày CT", "Số tiền", "Số tháng",
                "Bắt đầu PB", "Lũy kế 2025"])
    for k in khoan[:6]:
        w.writerow([k["ma"], k["noi_dung"], k["ngay_ct"].strftime("%d/%m/%Y"),
                    tien(k["tien"]), k["n"], ten_thang(k["dau"]),
                    tien(k["luy_ke"]) if k["luy_ke"] else "(trống)"])

truoc = sum(k["dau"] < DAU_NAM for k in khoan)
print(f"Đã tạo {FILE} (seed 2026, dữ liệu giả lập)")
print(f"  {len(khoan)} khoản chi phí trả trước, 3 bộ phận, tổng "
      f"{tien(sum(k['tien'] for k in khoan))} đ")
print(f"  Bắt đầu phân bổ từ {ten_thang(min(k['dau'] for k in khoan))} đến "
      f"{ten_thang(max(k['dau'] for k in khoan))}, từ "
      f"{min(k['n'] for k in khoan)} đến {max(k['n'] for k in khoan)} tháng")
print(f"  Bắt đầu trước {NAM}: {truoc} khoản (có lũy kế) · trong {NAM}: "
      f"{len(khoan) - truoc} khoản")
print("Lỗi cài sẵn:")
print(f"  {k_het['ma']}: đã phân bổ hết từ 10/2025 nhưng vẫn nằm trong sổ")
print(f"  {k_thieu['ma']}: lũy kế sổ cũ quên một tháng phân bổ")
print(f"  {k_dao['ma']}: lũy kế sổ cũ gõ đảo hai chữ số")
print(f"  {k_tre['ma']}: bắt đầu phân bổ 3 tháng sau ngày chứng từ")
print(f"  {k_chu['ma']}: ô số tiền lưu dạng chữ \"{tien(k_chu['tien'])}\"")
