"""Tạo dữ liệu GIẢ ĐỊNH cho video: danh sách nhân viên và đơn nghỉ năm 2026
của "Công ty TNHH Thiết bị Văn phòng Sao Mai" (tên công ty, tên người đều là
tên giả). Seed cố định 2025: chạy lại lúc nào cũng ra đúng các con số.
Cố tình cài sẵn các lỗi hay gặp: đơn trùng, đơn chồng ngày, đơn rơi vào
cuối tuần, ngày lễ, mã nhân viên gõ nhầm, người nghỉ vượt số phép."""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from quy_dinh import NGAY_LAM_VIEC

rd = random.Random(2025)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
      "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
NAM_GIOI = (["Văn", "Minh", "Hữu", "Quang", "Đức"],
            ["Bảo", "Hiếu", "Khoa", "Lộc", "Phong", "Quân", "Tùng", "Hải"])
NU_GIOI = (["Thị", "Ngọc", "Thu", "Kim", "Thanh"],
           ["Anh", "Châu", "Diệp", "Giang", "Linh", "My", "Nhi", "Thư", "Vy"])
BO_PHAN = ["Kế toán", "Kinh doanh", "Kho vận", "Hành chính", "Kỹ thuật"]

# Ngày nghỉ lễ MẪU năm 2026 (chỉ là ví dụ, hãy thay bằng lịch chính thức)
LE = [date(2026, 1, 1)] + [date(2026, 2, d) for d in range(16, 21)] + [
    date(2026, 4, 27), date(2026, 4, 30), date(2026, 5, 1),
    date(2026, 9, 1), date(2026, 9, 2)]

# 1) Danh sách 30 nhân viên, ngày vào làm từ 2013 đến 2026
dac_biet = {1: date(2015, 6, 1), 4: date(2021, 12, 1), 9: date(2016, 3, 14),
            17: date(2026, 3, 10), 23: date(2026, 7, 20), 28: date(2026, 10, 5)}
nv = []
for i in range(1, 31):
    dem, ten = rd.choice([NAM_GIOI, NU_GIOI])
    vao = dac_biet.get(i) or date(rd.randint(2013, 2025), rd.randint(1, 12),
                                  rd.randint(1, 28))
    nv.append({"Mã NV": f"NV{i:03d}",
               "Họ tên": f"{rd.choice(HO)} {rd.choice(dem)} {rd.choice(ten)}",
               "Bộ phận": BO_PHAN[(i - 1) % 5], "Ngày vào làm": vao})

# 2) Đơn nghỉ: 3-7 đơn mỗi người, rải đều cả năm
def ngay_lam(sau: date) -> date:
    while sau.weekday() not in NGAY_LAM_VIEC or sau in LE:
        sau += timedelta(days=1)
    return sau


don = []
def them(ma, tu, den, buoi="Cả ngày", loai="Phép năm", tt="Đã duyệt"):
    ten = next((n["Họ tên"] for n in nv if n["Mã NV"] == ma), "?")
    don.append({"Mã NV": ma, "Họ tên": ten, "Từ ngày": tu, "Đến ngày": den,
                "Buổi": buoi, "Loại nghỉ": loai, "Trạng thái": tt})


for n in nv:
    bat_dau = max(n["Ngày vào làm"], date(2026, 1, 2))
    for _ in range(rd.randint(3, 7)):
        tu = ngay_lam(bat_dau + timedelta(days=rd.randint(0, 340)))
        if tu.year > 2026:
            continue
        r = rd.random()
        if r < 0.25:
            den, buoi = tu, rd.choice(["Sáng", "Chiều"])
        else:
            den, buoi = tu + timedelta(days=rd.choice([0, 0, 1, 1, 2, 3, 4])), "Cả ngày"
        loai = rd.choices(["Phép năm", "Không lương", "Ốm đau (BHXH)"],
                          [85, 8, 7])[0]
        tt = rd.choices(["Đã duyệt", "Chờ duyệt", "Từ chối"], [88, 7, 5])[0]
        them(n["Mã NV"], tu, min(den, date(2026, 12, 31)), buoi, loai, tt)

# 3) Cài bẫy hay gặp
them("NV006", date(2026, 3, 9), date(2026, 3, 11))       # nộp hai lần
them("NV006", date(2026, 3, 9), date(2026, 3, 11))
them("NV012", date(2026, 6, 8), date(2026, 6, 12))       # hai đơn chồng ngày
them("NV012", date(2026, 6, 11), date(2026, 6, 15))
them("NV020", date(2026, 4, 30), date(2026, 5, 3))       # rơi vào lễ, cuối tuần
them("NV015", date(2026, 7, 17), date(2026, 7, 20))      # thứ Sáu → thứ Hai
them("NV025", date(2026, 8, 5), date(2026, 8, 5), "Sáng")
them("NV025", date(2026, 8, 5), date(2026, 8, 5), "Chiều")
them("NV31", date(2026, 10, 12), date(2026, 10, 13))     # gõ nhầm mã NV
them("NV008", date(2026, 5, 18), date(2026, 5, 29))      # nghỉ dài, vượt phép
them("NV008", date(2026, 10, 19), date(2026, 10, 23))
them("NV023", date(2026, 10, 26), date(2026, 11, 6))     # người mới, nghỉ quá
them("NV003", date(2026, 12, 21), date(2026, 12, 24))    # đã duyệt, chưa nghỉ

don.sort(key=lambda d: (d["Từ ngày"], d["Mã NV"]))
for i, d in enumerate(don, 1):
    d["Mã đơn"] = f"DP-{i:03d}"
cot = ["Mã đơn", "Mã NV", "Họ tên", "Từ ngày", "Đến ngày", "Buổi",
       "Loại nghỉ", "Trạng thái"]
bang_don = pd.DataFrame(don)[cot]

Path("du_lieu").mkdir(exist_ok=True)
pd.DataFrame(nv).to_excel("du_lieu/nhan_vien.xlsx", index=False)
bang_don.to_excel("du_lieu/don_nghi_phep.xlsx", index=False,
                  sheet_name="Đơn nghỉ")
# Bản CSV xuất từ phần mềm khác: ngày ghi dạng chữ dd/mm/yyyy
csv = bang_don.copy()
for c in ("Từ ngày", "Đến ngày"):
    csv[c] = [d.strftime("%d/%m/%Y") for d in csv[c]]
csv.to_csv("du_lieu/don_nghi_phep.csv", index=False, encoding="utf-8-sig")
pd.DataFrame({"Ngày lễ": [d.strftime("%d/%m/%Y") for d in LE]}).to_csv(
    "du_lieu/ngay_le_2026.csv", index=False)

print(f"Nhân viên: {len(nv)} người, vào làm từ "
      f"{min(n['Ngày vào làm'] for n in nv).year} đến 2026")
print(f"Đơn nghỉ: {len(don)} đơn, từ {don[0]['Từ ngày']:%d/%m} "
      f"đến {max(d['Đến ngày'] for d in don):%d/%m/%Y}")
print(bang_don["Loại nghỉ"].value_counts().to_string(header=False))
print(bang_don["Trạng thái"].value_counts().to_string(header=False))
print(f"Ngày lễ mẫu: {len(LE)} ngày → du_lieu/ngay_le_2026.csv")
print("Dữ liệu giả định, seed cố định 2025, không phải dữ liệu thật")
