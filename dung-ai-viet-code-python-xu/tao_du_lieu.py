"""Tạo file bảng kê bán hàng tháng 11/2026 GIẢ LẬP (seed cố định 63), có sẵn
những "bẫy" hay gặp trong file Excel văn phòng mà trợ lý AI không nhìn thấy.
Ghi thêm dap_so.json: doanh số thuần đúng từng đồng (vì mình tự tạo dữ liệu)."""
import json
import random
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Font

rd = random.Random(63)
FILE = "doanh_so_T11_2026.xlsx"
CHI_NHANH = ["Hà Nội", "Hải Phòng", "Đà Nẵng", "Nha Trang", "Cần Thơ"]
HANG = {"Giấy A4 (ram)": 75_000, "Mực in": 350_000, "Bàn phím": 250_000,
        "Chuột không dây": 150_000, "Ghế xoay": 1_250_000,
        "Máy hủy giấy": 3_900_000, "Bìa hồ sơ (hộp)": 120_000,
        "Bút bi (hộp)": 60_000}
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi"]
TEN = ["Văn An", "Thị Bình", "Minh Châu", "Quốc Dũng", "Thu Hà", "Đức Huy",
       "Thị Lan", "Văn Long", "Ngọc Mai", "Thanh Nam", "Thị Oanh", "Văn Phúc",
       "Thị Quyên", "Hữu Tài", "Thị Vân"]
NV = [(f"NV{i + 1:02d}", f"{rd.choice(HO)} {TEN[i]}", CHI_NHANH[i % 5])
      for i in range(15)]

don = []                                   # mỗi phần tử: một dòng bán hàng
for _ in range(400):
    ma, ten, cn = rd.choice(NV)
    hang = rd.choice(list(HANG))
    sl = rd.randint(1, 3) if HANG[hang] >= 1_000_000 else rd.randint(1, 20)
    don.append({"ngay": date(2026, 11, rd.randint(1, 30)), "cn": cn,
                "nv": ten, "hang": hang, "sl": sl, "gia": HANG[hang],
                "ghi_chu": "", "loai": "bán"})
for d in rd.sample(don, 12):                # đơn trả hàng: ghi SỐ DƯƠNG + ghi chú
    d.update(ghi_chu="Trả hàng", loai="trả", sl=rd.randint(1, 2))
for _ in range(8):                          # đơn tháng 12 nhập lẫn vào file T11
    ma, ten, cn = rd.choice(NV)
    hang = rd.choice(list(HANG))
    don.append({"ngay": date(2026, 12, rd.randint(1, 2)), "cn": cn, "nv": ten,
                "hang": hang, "sl": rd.randint(1, 5), "gia": HANG[hang],
                "ghi_chu": "", "loai": "tháng 12"})
don.sort(key=lambda d: d["ngay"])
for i, d in enumerate(don):
    d["ma_don"] = f"DH{11000 + i + 1}"
    d["tien"] = d["sl"] * d["gia"]

ban_thuong = [d for d in don if d["loai"] == "bán"]
for d in rd.sample(ban_thuong, 31):         # ngày dán từ nơi khác: thành chữ
    d["ngay_chu"] = True
for d in rd.sample(ban_thuong, 24):         # tiền dán từ nơi khác: thành chữ
    d["tien_chu"] = True
con_lai = [d for d in ban_thuong if not d.get("tien_chu")]
for d in rd.sample(con_lai, 2):             # quên nhập thành tiền
    d.update(tien_trong=True, loai="lạ")
d = rd.choice([d for d in con_lai if d["loai"] == "bán"])
d.update(ngay_sai="31/11/2026", loai="lạ")  # ngày không tồn tại

wb = Workbook()
hd = wb.active
hd.title = "Hướng dẫn"
for dong in ["HƯỚNG DẪN NHẬP BẢNG KÊ BÁN HÀNG",
             "1. Mỗi đơn hàng nhập một dòng ở sheet T11_2026.",
             "2. Đơn trả hàng: nhập số tiền DƯƠNG, cột Ghi chú ghi 'Trả hàng'.",
             "3. Không xóa dòng Tổng cộng ở cuối bảng."]:
    hd.append([dong])
ws = wb.create_sheet("T11_2026")
ws.append(["CÔNG TY TNHH THƯƠNG MẠI AN PHÚ (giả định)"])
ws.append(["BẢNG KÊ BÁN HÀNG THÁNG 11/2026"])
ws.append([])
ws.append(["STT", "Ngày", "Mã đơn", "Chi nhánh", "Nhân viên", "Mặt hàng",
           "Số lượng", "Đơn giá", "Thành tiền", "Ghi chú"])
for c in ws[4]:
    c.font = Font(bold=True)
tong_excel = 0                              # hàm SUM của Excel bỏ qua ô chữ
for i, d in enumerate(don, 1):
    ngay = d.get("ngay_sai") or (d["ngay"].strftime("%d/%m/%Y")
                                 if d.get("ngay_chu") else d["ngay"])
    if d.get("tien_trong"):
        tien = None
    elif d.get("tien_chu"):
        tien = f"{d['tien']:,}".replace(",", ".")
    else:
        tien = d["tien"]
        tong_excel += tien
    ws.append([i, ngay, d["ma_don"], d["cn"], d["nv"], d["hang"], d["sl"],
               d["gia"], tien, d["ghi_chu"] or None])
    r = ws.max_row
    ws.cell(r, 2).number_format = "DD/MM/YYYY"
    ws.cell(r, 9).number_format = "#,##0"
ws.append(["Tổng cộng", None, None, None, None, None, None, None, tong_excel])
ws.cell(ws.max_row, 9).number_format = "#,##0"
wb.save(FILE)

# Đáp số đúng: chỉ đơn tháng 11 đọc được; trả hàng thì trừ
dap_so = {cn: 0 for cn in CHI_NHANH}
for d in don:
    if d["loai"] == "bán":
        dap_so[d["cn"]] += d["tien"]
    elif d["loai"] == "trả":
        dap_so[d["cn"]] -= d["tien"]
json.dump(dap_so, open("dap_so.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

dem = lambda k: sum(1 for d in don if d.get(k))
print(f"Đã tạo {FILE} (dữ liệu giả lập, seed 63)")
print(f"  Sheet: {wb.sheetnames}  · tiêu đề cột ở dòng 4")
print(f"  {len(don)} dòng đơn hàng + 1 dòng Tổng cộng ở cuối")
print("Các bẫy cài sẵn:")
print(f"  Ngày gõ dạng chữ dd/mm/yyyy : {dem('ngay_chu'):>3} dòng")
print(f"  Thành tiền là chữ '1.250.000': {dem('tien_chu'):>3} dòng")
print(f"  Đơn trả hàng (ghi số dương)  : "
      f"{sum(d['loai'] == 'trả' for d in don):>3} dòng")
print(f"  Đơn tháng 12 nhập lẫn vào    : "
      f"{sum(d['loai'] == 'tháng 12' for d in don):>3} dòng")
print(f"  Thành tiền bị trống          : {dem('tien_trong'):>3} dòng")
print(f"  Ngày không tồn tại 31/11     : {dem('ngay_sai'):>3} dòng")
tong = sum(dap_so.values())
print(f"Đáp số doanh số thuần T11: {tong:,} đồng".replace(",", "."))
