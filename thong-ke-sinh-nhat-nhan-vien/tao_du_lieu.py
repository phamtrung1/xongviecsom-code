"""Tạo danh sách nhân sự GIẢ LẬP (Excel) để thử script thống kê sinh nhật.

Dữ liệu tổng hợp, tên người là tên giả, seed cố định 2027. Cột Ngày sinh
cố tình trộn nhiều kiểu như file nhân sự ngoài đời: ô ngày tháng thật,
ngày gõ dạng chữ, số sê-ri Excel, vài ô sai và vài dòng trùng mã.
"""
import random
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

rd = random.Random(2027)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ",
      "Ngô", "Dương", "Lý", "Hồ", "Phan", "Trịnh", "Mai", "Đinh", "Cao"]
DEM_NAM = ["Văn", "Minh", "Quốc", "Đức", "Thành", "Hữu", "Gia", "Tuấn"]
DEM_NU = ["Thị", "Thu", "Ngọc", "Thanh", "Hồng", "Phương", "Mỹ", "Kim"]
TEN_NAM = ["An", "Bảo", "Cường", "Dũng", "Hải", "Hiếu", "Khoa", "Long",
           "Nam", "Phong", "Quân", "Sơn", "Tâm", "Thắng", "Trung", "Vinh"]
TEN_NU = ["Anh", "Châu", "Diệp", "Giang", "Hà", "Hạnh", "Lan", "Linh",
          "Mai", "Nga", "Oanh", "Quyên", "Thảo", "Trang", "Vy", "Yến"]
PHONG = ["Kinh doanh"] * 4 + ["Kho vận"] * 3 + ["Kế toán"] * 2 + \
        ["Hành chính – Nhân sự", "Kỹ thuật", "Kỹ thuật", "Chăm sóc KH"]

nguoi = []
for i in range(1, 149):
    nu = rd.random() < 0.5
    ten = " ".join([rd.choice(HO), rd.choice(DEM_NU if nu else DEM_NAM),
                    rd.choice(TEN_NU if nu else TEN_NAM)])
    sinh = date(1968, 1, 1) + timedelta(days=rd.randint(0, 35 * 365))
    nguoi.append({"ma": f"NV{i:03d}", "ten": ten, "phong": rd.choice(PHONG),
                  "sinh": sinh, "tt": "Đang làm việc"})

# Hai trường hợp đặc biệt: tên rất dài, và sinh ngày 29/02
nguoi[44].update(ten="Công Tằng Tôn Nữ Thị Ngọc Trâm", sinh=date(1994, 1, 16))
nguoi[90].update(ten="Lâm Gia Huy", sinh=date(1996, 2, 29))

chi_so = [i for i in range(148) if i not in (44, 90)]
rd.shuffle(chi_so)
for i in chi_so[:8]:
    nguoi[i]["tt"] = "Đã nghỉ việc"
con_lam = chi_so[8:]
for p in nguoi:
    p["o"] = p["sinh"]                       # mặc định: ô ngày tháng thật

# Ngày gõ dạng chữ và số sê-ri Excel (ô để định dạng General)
for i in con_lam[:18]:
    nguoi[i]["o"] = nguoi[i]["sinh"].strftime("%d/%m/%Y")
for i in con_lam[18:22]:
    nguoi[i]["o"] = nguoi[i]["sinh"].strftime("%d-%m-%Y")
for i in con_lam[22:24]:
    nguoi[i]["o"] = nguoi[i]["sinh"].strftime("%d.%m.%Y")
for i in con_lam[24:29]:
    nguoi[i]["o"] = (nguoi[i]["sinh"] - date(1899, 12, 30)).days
# Sáu ô sai hay gặp
sai = ["31/02/1991", "04/23/1993", None, 1988, "12/05/2026", "30/02/1989"]
for i, v in zip(con_lam[29:35], sai):
    nguoi[i]["o"] = v

dong = [nguoi[i] for i in range(148)]
dong += [dict(nguoi[con_lam[40]]), dict(nguoi[con_lam[41]])]  # dán trùng

wb = Workbook()
ws = wb.active
ws.title = "Nhân sự"
ws.append(["Mã NV", "Họ tên", "Phòng ban", "Ngày sinh", "Trạng thái"])
for c in ws[1]:
    c.font = Font(bold=True)
for p in dong:
    ws.append([p["ma"], p["ten"], p["phong"], p["o"], p["tt"]])
    o = ws.cell(ws.max_row, 4)
    if isinstance(p["o"], date):
        o.value = datetime(p["o"].year, p["o"].month, p["o"].day)
        o.number_format = "dd/mm/yyyy"
Path("du_lieu").mkdir(exist_ok=True)
wb.save("du_lieu/danh_sach_nhan_su.xlsx")

print("Đã tạo du_lieu/danh_sach_nhan_su.xlsx (dữ liệu giả lập, seed 2027)")
print(f"{len(dong)} dòng, công ty giả định, tên người là tên giả")
print("Cột Ngày sinh cố tình trộn nhiều kiểu:")
o_that = sum(isinstance(p["o"], date) for p in dong)
print(f"  Ô ngày tháng thật         : {o_that} (kể cả người đã nghỉ)")
print("  Chữ dạng 15/03/1990       : 18")
print("  Chữ dạng 15-03-1990       : 4")
print("  Chữ dạng 15.03.1990       : 2")
print("  Số sê-ri Excel (General)  : 5")
print("  Ô sai hoặc trống          : 6")
print("Bẫy khác: 8 người đã nghỉ việc, 2 dòng dán trùng mã NV,")
print("  1 người sinh 29/02, 1 người tên rất dài")
