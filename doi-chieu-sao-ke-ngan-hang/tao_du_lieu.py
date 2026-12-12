"""Tạo dữ liệu tổng hợp (seed cố định) cho tháng 10/2026 của một công ty
giả định: sao kê ngân hàng (CSV) và sổ chi tiết tài khoản 112 (Excel).
Cài sẵn 6 kiểu lệch hay gặp để demo đối chiếu."""
import csv
import random
from datetime import date, timedelta

from openpyxl import Workbook
from openpyxl.styles import Font

CONG_TY = "Công ty TNHH Thương mại Sao Mai (giả định)"
DAU_KY = 245_300_000
rng = random.Random(2026)
KHACH = [("Cửa hàng Bình An", "BINH AN"), ("Siêu thị Hoa Sen", "HOA SEN"),
         ("Đại lý Phú Quý", "PHU QUY"), ("Công ty CP Minh Phát", "MINH PHAT"),
         ("Công ty TNHH Gia Khang", "GIA KHANG")]
NCC = [("Công ty CP Bao bì Đông Á", "BAO BI DONG A"),
       ("Xưởng in Tân Tiến", "IN TAN TIEN"),
       ("Vận tải Nhật Quang", "VT NHAT QUANG")]


def ngay(d):
    return date(2026, 10, d)


# Mỗi giao dịch: (ngày sổ, ngày ngân hàng, số tiền có dấu, diễn giải sổ,
# diễn giải ngân hàng). Tiền vào là số dương, tiền ra là số âm.
gd = []
for _ in range(16):
    ten, ma = rng.choice(KHACH)
    tien = rng.randrange(30, 450) * 100_000 + rng.choice([0, 0, 50_000])
    gd.append([rng.randint(1, 28), tien, ten, ma])
for _ in range(10):
    ten, ma = rng.choice(NCC)
    tien = rng.randrange(20, 250) * 100_000 + rng.choice([0, 0, 0, 50_000])
    gd.append([rng.randint(1, 28), -tien, ten, ma])
co_dinh = [(5, -18_000_000, "Tiền thuê kho tháng 10", "TT THUE KHO T10"),
           (9, -86_450_000, "Trả lương tháng 9", "CHI LUONG T9"),
           (20, -21_384_000, "Nộp BHXH tháng 10", "NOP BHXH T10"),
           (24, -1_320_000, "Cước viễn thông tháng 10", "CUOC VIEN THONG")]

so, nh = [], []          # dòng sổ chi tiết, dòng sao kê
hd = 1201
for d, tien, ten, ma in sorted(gd):
    lech = rng.choice([0, 0, 0, 1, 1, 2])        # ngân hàng ghi trễ 0-2 ngày
    if tien > 0:
        so.append((ngay(d), tien, f"Thu tiền HĐ {hd:07d} - {ten}"))
        nh.append((ngay(d + lech), tien, f"{ma} TT HD {hd:07d}"))
        hd += 1
    else:
        so.append((ngay(d), tien, f"Trả tiền hàng - {ten}"))
        nh.append((ngay(d + lech), tien, f"CK DEN {ma}"))
for d, tien, dg, ma in co_dinh:
    so.append((ngay(d), tien, dg))
    nh.append((ngay(d + 1), tien, ma))

# --- 6 kiểu lệch cài sẵn -------------------------------------------------
# 1) Tiền điện: ngân hàng trừ 1 lần, sổ nhập 2 lần (trùng)
so += [(ngay(22), -4_236_500, "Tiền điện tháng 10")] * 2
nh.append((ngay(23), -4_236_500, "TIEN DIEN T10"))
# 2) Khách chuyển 1 hóa đơn thành 2 lần, sổ ghi 1 dòng
so.append((ngay(14), 50_000_000, "Thu tiền HĐ 0001288 - Công ty CP Minh Phát"))
nh.append((ngay(14), 30_000_000, "MINH PHAT TT HD 1288 L1"))
nh.append((ngay(16), 20_000_000, "MINH PHAT TT HD 1288 L2"))
# 3) Gõ nhầm số tiền: đảo hai chữ số 8 và 6
so.append((ngay(20), 15_680_000, "Thu tiền HĐ 0001301 - Công ty TNHH Gia Khang"))
nh.append((ngay(20), 15_860_000, "GIA KHANG TT HD 1301"))
# 4) Phí và lãi ngân hàng: chỉ có trên sao kê
nh += [(ngay(31), -22_000, "PHI QUAN LY TAI KHOAN T10"),
       (ngay(31), -11_000, "PHI SMS BANKING T10"),
       (ngay(31), 38_450, "LAI TIEN GUI KKH T10")]
# 5) Ủy nhiệm chi lập 30/10, ngân hàng 02/11 mới trừ tiền (lệch thời điểm)
so.append((ngay(30), -12_500_000, "Trả tiền hàng - Công ty CP Bao bì Đông Á"))
# 6) Khách chuyển tiền 31/10, kế toán chưa nhận được giấy báo có
nh.append((ngay(31), 8_400_000, "PHU QUY CK TIEN HANG"))


TK = {"hàng": "331", "lương": "334", "BHXH": "3383"}   # còn lại: 642


def so_vn(x):
    return f"{x:,}".replace(",", ".") if x else ""


# Sao kê: ngân hàng ghi "Ghi có" khi tiền VÀO tài khoản của công ty
nh.sort(key=lambda r: r[0])
du = DAU_KY
with open("sao_ke_ngan_hang.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, quoting=csv.QUOTE_NONNUMERIC)
    w.writerow(["Ngày GD", "Số tham chiếu", "Diễn giải",
                "Ghi nợ", "Ghi có", "Số dư"])
    for i, (d, tien, dg) in enumerate(nh, 1):
        du += tien
        w.writerow([f"{d:%d/%m/%Y}", f"FT26{d:%m%d}{i:04d}", dg,
                    so_vn(-tien if tien < 0 else 0),
                    so_vn(tien if tien > 0 else 0), so_vn(du)])
du_nh = du

# Sổ chi tiết TK 112: "Nợ" là tiền VÀO, "Có" là tiền ra (ngược tên sao kê)
so.sort(key=lambda r: r[0])
wb = Workbook()
ws = wb.active
ws.title = "Sổ chi tiết 112"
ws.append(["Ngày CT", "Số CT", "Diễn giải", "TK đối ứng", "Nợ", "Có",
           "Số dư"])
for c in ws[1]:
    c.font = Font(bold=True)
du, bc, unc = DAU_KY, 0, 0
for d, tien, dg in so:
    du += tien
    if tien > 0:
        bc += 1
        sct, tk = f"BC-{bc:03d}", "131"
    else:
        unc += 1
        sct = f"UNC-{unc:03d}"
        tk = next((v for k, v in TK.items() if k in dg), "642")
    ws.append([d, sct, dg, tk, max(tien, 0), max(-tien, 0), du])
    ws.cell(ws.max_row, 1).number_format = "dd/mm/yyyy"
    for col in (5, 6, 7):
        ws.cell(ws.max_row, col).number_format = "#,##0"
wb.save("so_chi_tiet_112.xlsx")

print(CONG_TY)
print("Dữ liệu tổng hợp, seed 2026, tháng 10/2026")
print("Cài sẵn 6 kiểu lệch để thử đối chiếu")
print(f"Số dư đầu kỳ (cả hai bên): {so_vn(DAU_KY)} đồng")
print(f"sao_ke_ngan_hang.csv : {len(nh)} giao dịch, cuối kỳ {so_vn(du_nh)}")
print(f"so_chi_tiet_112.xlsx : {len(so)} bút toán,  cuối kỳ {so_vn(du)}")
