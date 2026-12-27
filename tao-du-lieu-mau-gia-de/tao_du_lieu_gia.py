"""Tạo file dữ liệu GIẢ cùng khuôn với file thật, chỉ dựa vào khuon.json.

Script này không mở file thật. Seed cố định nên chạy lại ra đúng bảng cũ.
Cách dùng: python tao_du_lieu_gia.py [số dòng]
"""
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

SO_DONG = int(sys.argv[1]) if len(sys.argv) > 1 else 300
rd = random.Random(110)
KHUON = json.load(open("khuon.json", encoding="utf-8"))
khuon = KHUON["cot"]
HO = ["Lâm", "Mai", "Trịnh", "Lương", "Hồ", "Phan", "Tô", "Nguyễn", "Lê"]
DEM = ["Gia", "Khánh", "Bảo", "Thị", "Văn", "Diệu", "Đức"]
TEN = ["Mẫu", "Thử", "Kiểm", "Hà", "Lộc", "Trà", "Tùng", "My", "Sơn"]
GHI_CHU = ["Ghi chú mẫu số 1", "Ghi chú mẫu dài hơn một chút số 2",
           "Dòng thử ghi chú số 3"]


def sinh(c):                                  # một giá trị giả cho cột c
    k = c["kieu"]
    if k == "danh mục":
        gia_tri, so_lan = zip(*c["gia_tri"])      # giữ đúng tỉ lệ file thật
        return rd.choices(gia_tri, so_lan)[0]
    if k == "số":
        return rd.randrange(c["min"], c["max"] + 1, c["buoc"])
    if k == "ngày":
        dau = date(c["tu_nam"], 1, 1)
        return dau + timedelta(days=rd.randint(
            0, (date(c["den_nam"], 12, 31) - dau).days))
    if k == "mã":
        m = rd.choices(list(c["mau"]), list(c["mau"].values()))[0]
        return "".join(rd.choice("0123456789") if x == "9" else x for x in m)
    if k == "họ tên":
        return f"{rd.choice(HO)} {rd.choice(DEM)} {rd.choice(TEN)}"
    return rd.choice(GHI_CHU)


bang = []
for _ in range(SO_DONG):
    dong = {}
    for c in khuon:
        dong[c["ten"]] = None if rd.random() < c["trong"] else sinh(c)
    bang.append(dong)

# Mã không trùng: sinh lại cho tới khi khác hết các mã đã có
for c in (c for c in khuon if c.get("khong_trung")):
    da_co = set()
    for d in bang:
        while d[c["ten"]] in da_co:
            d[c["ten"]] = sinh(c)
        da_co.add(d[c["ten"]])

# Ràng buộc giữa các cột (khuôn từng cột không tự biết điều này)
for d in bang:
    if d["Loại HĐ"] == "Không xác định thời hạn":
        d["Ngày hết hạn HĐ"] = None
    elif d["Ngày hết hạn HĐ"] is None:
        d["Ngày hết hạn HĐ"] = sinh(next(c for c in khuon
                                         if c["ten"] == "Ngày hết hạn HĐ"))

# Lặp lại kiểu "bẩn" đã thấy trong file thật: số gõ thành chữ
so = lambda x: f"{x:,}".replace(",", ".")
for c in (c for c in khuon if c.get("o_dang_chu")):
    n = max(1, round(c["o_dang_chu"] * SO_DONG / KHUON["so_dong"]))
    for d in rd.sample([d for d in bang if d[c["ten"]] is not None], n):
        d[c["ten"]] = so(d[c["ten"]])

# Bẫy thêm để thử script: 1 mã NV trùng, 2 ô phòng ban có dấu cách thừa
bang[-1]["Mã NV"] = bang[0]["Mã NV"]
for d in rd.sample(bang[1:-1], 2):
    d["Phòng ban"] += " "

wb = Workbook()
ws = wb.active
ws.title = "DU_LIEU_GIA"
ws.append([c["ten"] for c in khuon])
for d in bang:
    ws.append(list(d.values()))
for c, cot in zip(khuon, ws.iter_cols(min_row=2)):
    if c["kieu"] == "ngày":
        for o in cot:
            o.number_format = "DD/MM/YYYY"
Path("du_lieu_gia").mkdir(exist_ok=True)
wb.save("du_lieu_gia/nhan_su_GIA.xlsx")

print(f"Đã tạo du_lieu_gia/nhan_su_GIA.xlsx: {SO_DONG} dòng giả, seed 110")
print("(chỉ đọc khuon.json, không mở file thật)")
for c in khuon:
    if c.get("o_dang_chu"):
        n = sum(isinstance(d[c["ten"]], str) for d in bang)
        print(f"  Lặp lại lỗi của file thật: {n} ô '{c['ten']}' dạng chữ")
print("  Bẫy thêm: 1 mã NV trùng, 2 ô 'Phòng ban' có dấu cách thừa")
print("Năm dòng đầu (một số cột):")
for d in bang[:5]:
    print(f"  {d['Mã NV']}  {d['Họ tên']:<18}{d['CCCD'] or '':<14}"
          f"{d['Phòng ban']:<22}{d['Lương cơ bản']}")
