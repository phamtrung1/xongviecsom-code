"""Tạo file xuất từ máy chấm công GIẢ LẬP: 25 nhân viên, tháng 10/2026.

Dữ liệu tổng hợp (tên người là tên giả), seed cố định 2026, nên chạy lại
lúc nào cũng ra đúng các con số. Cố tình cài sẵn những lỗi hay gặp trong
file máy chấm công thật để kiểm tra script tính công.
"""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

rd = random.Random(2026)
TEN = ["Nguyễn Văn An", "Trần Thị Bích", "Lê Minh Cường", "Phạm Thu Dung",
       "Hoàng Văn Đức", "Vũ Thị Hà", "Đặng Quốc Huy", "Bùi Thị Hương",
       "Đỗ Văn Khánh", "Ngô Thị Lan", "Dương Văn Long", "Lý Thị Mai",
       "Hồ Văn Nam", "Trịnh Thị Ngọc", "Phan Văn Phúc", "Mai Thị Quỳnh",
       "Tạ Văn Sơn", "Lương Thị Thảo", "Đinh Văn Thắng", "Cao Thị Trang",
       "Võ Văn Tuấn", "Châu Thị Uyên", "Kiều Văn Việt", "La Thị Xuân",
       "Tô Thị Yến"]
NV = {f"NV{i:03d}": ten for i, ten in enumerate(TEN, 1)}
MA = list(NV)
NGAY = [date(2026, 10, d) for d in range(1, 32)]
NGAY_LAM = [d for d in NGAY if d.weekday() <= 5]        # thứ Hai .. thứ Bảy
CN_18, CN_25 = date(2026, 10, 18), date(2026, 10, 25)   # hai ngày Chủ nhật
DEM = date(2026, 10, 16)                                # đêm xuất hàng gấp

# Thói quen từng người: lệch giờ đến (phút so với 8:00) và hay ở lại không
lech = {m: rd.choice([-15, -13, -11, -9]) for m in MA}
lech.update({"NV007": 6, "NV013": 4, "NV021": 2, "NV004": 0})
o_lai = {m: rd.choice([0.0, 0.04, 0.08, 0.12]) for m in MA}

cham = []                                    # (mã NV, thời điểm)


def them(ma, ngay, phut):                    # phút tính từ 0 giờ của "ngay"
    luc = datetime(ngay.year, ngay.month, ngay.day) + timedelta(
        minutes=phut, seconds=rd.randint(0, 59))
    cham.append((ma, luc))


# Chọn trước các ngày "có vấn đề" (không trùng nhau)
qua_dem = rd.sample(MA, 3)
cap = [(m, d) for m in MA for d in NGAY_LAM
       if not (m in qua_dem and d in (DEM, DEM + timedelta(days=1)))]
rd.shuffle(cap)
vang = set(cap[:18])
quen_ra, quen_vao = cap[18:28], cap[28:31]
quen_ra_co_trua = quen_ra[0]                 # chấm trưa rồi quên chấm ra
nua_ngay = cap[31]                           # xin nghỉ buổi chiều

for m in MA:
    for d in NGAY_LAM:
        if (m, d) in vang:
            continue
        vao = 480 + round(rd.gauss(lech[m], 6 if lech[m] > -5 else 3))
        if rd.random() < 0.01:
            vao = 480 + rd.randint(40, 95)   # thỉnh thoảng đến rất muộn
        ra = 1020 + rd.randint(0, 20)
        if rd.random() < o_lai[m]:
            ra = 1020 + rd.randint(35, 170)  # ở lại tăng ca
        elif rd.random() < 0.02:
            ra = 1020 - rd.randint(8, 40)    # xin về sớm một chút
        trua = rd.random() < 0.12
        if (m, d) == quen_ra_co_trua:
            them(m, d, vao); them(m, d, 720 + rd.randint(0, 5))
            them(m, d, 770 + rd.randint(0, 8))
        elif (m, d) in quen_ra:
            them(m, d, vao)
        elif (m, d) in quen_vao:
            them(m, d, ra)
        elif (m, d) == nua_ngay:
            them(m, d, vao); them(m, d, 720 + rd.randint(0, 9))
        else:
            them(m, d, vao)
            if trua:
                them(m, d, 720 + rd.randint(0, 6))
                them(m, d, 772 + rd.randint(0, 7))
            if m in qua_dem and d == DEM:
                ra = 1440 + rd.randint(10, 45)   # về sau nửa đêm
            them(m, d, ra)

# Làm Chủ nhật: 18/10 cả ngày (7 người), 25/10 buổi sáng (2 người)
for m in rd.sample(MA, 7):
    them(m, CN_18, 480 + rd.randint(-8, 3))
    them(m, CN_18, 1020 + rd.randint(0, 9))
for m in rd.sample(MA, 2):
    them(m, CN_25, 480 + rd.randint(-6, 2))
    them(m, CN_25, 720 + rd.randint(0, 8))

# Bấm 2 lần liền (máy kêu chậm, bấm lại): 41 lần chấm thừa
for m, luc in rd.sample(cham, 41):
    cham.append((m, luc + timedelta(seconds=rd.randint(4, 50))))

cham.sort(key=lambda x: (x[1], x[0]))
Path("du_lieu").mkdir(exist_ok=True)
with open("du_lieu/cham_cong_T10_2026.csv", "w", newline="",
          encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã NV", "Họ tên", "Ngày giờ chấm"])
    for m, luc in cham:
        w.writerow([m, NV[m], luc.strftime("%d/%m/%Y %H:%M:%S")])

# Bản .xlsx cùng dữ liệu, cột ngày giờ là ô ngày giờ thật (như nhiều phần
# mềm chấm công xuất ra) để thử script với file Excel
pd.DataFrame([(m, NV[m], luc) for m, luc in cham],
             columns=["Mã NV", "Họ tên", "Ngày giờ chấm"]).to_excel(
    "du_lieu/cham_cong_T10_2026.xlsx", index=False)

so = lambda x: f"{x:,}".replace(",", ".")
print("Đã tạo du_lieu/cham_cong_T10_2026.csv và bản .xlsx cùng dữ liệu")
print("(dữ liệu giả lập, tên người là tên giả, seed 2026)")
print(f"{len(NV)} nhân viên, {so(len(cham))} lần chấm, 01/10 đến 31/10/2026")
print("Các vấn đề cài sẵn để kiểm tra script:")
print("  Bấm chấm 2 lần liền        : 41 lần")
print("  Quên chấm ra               : 10 ngày (1 ngày có chấm giờ trưa)")
print("  Quên chấm vào              : 3 ngày")
print("  Xin nghỉ buổi chiều        : 1 ngày")
print("  Về sau nửa đêm (đêm 16/10) : 3 người")
print("  Đi làm Chủ nhật 18 và 25/10: 9 ca")
print("  Vắng cả ngày               : 18 ngày")
