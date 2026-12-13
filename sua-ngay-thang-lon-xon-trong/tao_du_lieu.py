"""Tạo dữ liệu mẫu TỔNG HỢP: sổ hóa đơn đầu vào của 3 chi nhánh và 1 tệp bổ sung,
cột "Ngày hóa đơn" lộn xộn đúng kiểu hay gặp. Seed cố định nên chạy lại ra y hệt.
Đáp án (ngày đúng của từng dòng) ghi riêng vào dap_an.csv, chỉ dùng để chấm điểm."""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import Workbook

random.seed(808)
OUT = Path("du_lieu")
OUT.mkdir(exist_ok=True)
NCC = ["Cty TNHH Giấy Sao Mai", "Cty CP Bao Bì Hưng Phát", "Cty TNHH Mực In Lam Sơn",
       "Cty CP Vận Tải Bến Thành", "Cty TNHH Thiết Bị Văn Phòng Á Đông",
       "Cty TNHH Nước Uống Suối Mát", "Cty CP Điện Máy Phú Quý"]
DAU, CUOI = date(2026, 1, 1), date(2026, 11, 30)


def ngay_ngau_nhien(chi_ngay_nho=False):
    while True:
        d = DAU + timedelta(days=random.randrange((CUOI - DAU).days + 1))
        if not chi_ngay_nho or d.day <= 12:
            return d


def ghi_xlsx(ten, dong):
    wb = Workbook()
    ws = wb.active
    ws.append(["Số HĐ", "Nhà cung cấp", "Ngày hóa đơn", "Số tiền"])
    for so, ncc, ngay, tien in dong:
        ws.append([so, ncc, ngay, tien])
        if isinstance(ngay, datetime):
            ws.cell(ws.max_row, 3).number_format = "DD/MM/YYYY"
    wb.save(OUT / ten)


dap_an, thong_ke = [], {}


def them(ten, i, dung, kieu):
    dap_an.append([ten, i + 2, dung.isoformat() if dung else ""])
    thong_ke.setdefault(ten, {}).setdefault(kieu, 0)
    thong_ke[ten][kieu] += 1


def tien():
    return random.randrange(5, 900) * 10_000


# 1) Hà Nội: phần mềm kế toán xuất ra, rồi nhiều người dán thêm, sửa tay.
# Cài 4 ô hỏng thật: không có ngày đúng nào để khôi phục.
HONG = {17: "31/02/2026", 58: "chưa có", 93: "05/03/2062", 104: None}
dong = []
for i in range(120):
    d = ngay_ngau_nhien()
    r = random.random()
    if i in HONG:
        gt, kieu, d = HONG[i], "ô hỏng (cài sẵn)", None
    elif r < 0.45:
        gt, kieu = datetime(d.year, d.month, d.day), "ô ngày thật"
    elif r < 0.62:
        gt, kieu = (d - date(1899, 12, 30)).days, "số serial"
    elif r < 0.80:
        gt, kieu = f"{d:%d/%m/%Y}" + random.choice(["", " ", "  "]), "chữ dd/mm/yyyy"
    elif r < 0.87:
        gt, kieu = f"{d.day}.{d.month}.{d:%Y}", "chữ có dấu chấm"
    elif r < 0.93:
        gt, kieu = f"{d:%d/%m/%y}", "chữ năm 2 số"
    else:
        gt, kieu = f"ngày {d.day} tháng {d.month} năm {d.year}", "chữ ngày tháng năm"
    dong.append([f"HN-{i + 1:04d}", random.choice(NCC), gt, tien()])
    them("hoa_don_HN.xlsx", i, d, kieu)
ghi_xlsx("hoa_don_HN.xlsx", dong)

# 2) Đà Nẵng: gõ tay dd/mm/yyyy trên máy cài định dạng ngày kiểu Mỹ.
# Ngày <= 12 bị Excel hiểu thành tháng/ngày -> ô ngày thật nhưng ĐẢO; ngày > 12 nằm lại dạng chữ.
dong = []
for i in range(60):
    d = ngay_ngau_nhien()
    if d.day <= 12:
        gt, kieu = datetime(d.year, d.day, d.month), "ô ngày bị đảo"
    else:
        gt, kieu = f"{d:%d/%m/%Y}", "chữ dd/mm/yyyy"
    dong.append([f"DN-{i + 1:04d}", random.choice(NCC), gt, tien()])
    them("hoa_don_DN.xlsx", i, d, kieu)
ghi_xlsx("hoa_don_DN.xlsx", dong)

# 3) Cần Thơ: tải từ một trang web bán hàng, ngày dạng mm/dd/yyyy kèm giờ.
with open(OUT / "hoa_don_CT.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Số HĐ", "Nhà cung cấp", "Ngày hóa đơn", "Số tiền"])
    for i in range(80):
        d = ngay_ngau_nhien()
        gio = f"{random.randrange(7, 21):02d}:{random.randrange(60):02d}"
        w.writerow([f"CT-{i + 1:04d}", random.choice(NCC), f"{d:%m/%d/%Y} {gio}",
                    tien()])
        them("hoa_don_CT.csv", i, d, "chữ mm/dd/yyyy kèm giờ")

# 4) Tệp bổ sung: 8 dòng gõ tay, mọi ngày đều <= 12 nên không có bằng chứng thứ tự.
dong = []
for i in range(8):
    d = ngay_ngau_nhien(chi_ngay_nho=True)
    dong.append([f"BS-{i + 1:04d}", random.choice(NCC), f"{d:%d/%m/%Y}", tien()])
    them("hoa_don_bo_sung.xlsx", i, d, "chữ dd/mm/yyyy")
ghi_xlsx("hoa_don_bo_sung.xlsx", dong)

with open("dap_an.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([["tep", "dong", "ngay_dung"]] + dap_an)

print(f"Đã tạo 4 tệp, tổng {len(dap_an)} hóa đơn (dữ liệu giả lập, seed 808):")
for ten, kieu in thong_ke.items():
    print(f"  {ten}: {sum(kieu.values())} dòng")
    for k, n in sorted(kieu.items(), key=lambda x: -x[1]):
        print(f"      {k:<26}{n:>4}")
print("4 ô hỏng ở Hà Nội: 31/02/2026, 'chưa có', năm 2062, ô trống")
