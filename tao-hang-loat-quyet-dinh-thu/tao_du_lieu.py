"""Tạo file danh_sach.xlsx giả lập (seed cố định) với 2 sheet:
- "Khen thưởng": danh sách nhân viên được khen thưởng cuối năm 2026
- "Khách mời":   danh sách khách mời dự hội nghị khách hàng
Dữ liệu tổng hợp, tên người và tên công ty đều là tên giả."""
import random
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font

rd = random.Random(2026)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
      "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
DEM = {"Ông": ["Văn", "Minh", "Quốc", "Đức", "Hữu", "Thanh"],
       "Bà": ["Thị", "Ngọc", "Thu", "Thanh", "Mỹ", "Kim"]}
TEN = {"Ông": ["An", "Bình", "Cường", "Dũng", "Hải", "Hùng", "Khoa", "Long",
               "Nam", "Phúc", "Quân", "Sơn", "Tài", "Thắng", "Trí", "Vinh"],
       "Bà": ["Anh", "Châu", "Diệp", "Giang", "Hà", "Hạnh", "Hoa", "Lan",
              "Linh", "Mai", "Ngân", "Oanh", "Phương", "Thảo", "Trang", "Yến"]}
PHONG = ["Phòng Hành chính – Nhân sự", "Phòng Kế toán", "Phòng Kỹ thuật",
         "Phòng Kinh doanh & Marketing", "Bộ phận Kho vận"]
CHUC_VU = ["Nhân viên"] * 6 + ["Chuyên viên"] * 3 + ["Tổ trưởng"]
DANH_HIEU = [("Nhân viên xuất sắc năm 2026", 5_000_000, 1),
             ("Nhân viên tiêu biểu năm 2026", 3_000_000, 3),
             ("Hoàn thành tốt nhiệm vụ năm 2026", 1_500_000, 6)]


def nguoi():
    xung = rd.choice(["Ông", "Bà"])
    ten = f"{rd.choice(HO)} {rd.choice(DEM[xung])} {rd.choice(TEN[xung])}"
    return xung, ten


wb = Workbook()
ws = wb.active
ws.title = "Khen thưởng"
ws.append(["Số QĐ", "Mã NV", "Danh xưng", "Họ tên", "Chức vụ", "Phòng ban",
           "Danh hiệu", "Số tiền", "Ngày ký"])
ngay_ky = datetime(2026, 12, 26)
ma = rd.sample(range(1, 400), 48)
for i in range(48):
    xung, ten = nguoi()
    dh, tien, _ = rd.choices(DANH_HIEU, weights=[d[2] for d in DANH_HIEU])[0]
    ws.append([101 + i, f"HD{ma[i]:04d}", xung, ten, rd.choice(CHUC_VU),
               rd.choice(PHONG), dh, tien, ngay_ky])

# Bẫy hay gặp ngoài đời (dòng Excel = dòng trong bảng, tiêu đề là dòng 1)
ws["D17"] = None                                   # quên điền họ tên
ws["D8"] = "  " + ws["D8"].value.replace(" ", "   ", 1) + " "   # thừa dấu cách
ws["D30"] = ws["D30"].value + "  "
for c in "ABCDEFGHI":                              # dán trùng dòng 12 vào dòng 40
    ws[f"{c}40"] = ws[f"{c}12"].value
ws["A40"] = 139
for r in range(2, ws.max_row + 1):
    ws[f"H{r}"].number_format = "#,##0"
    ws[f"I{r}"].number_format = "dd/mm/yyyy"

km = wb.create_sheet("Khách mời")
km.append(["Mã KM", "Danh xưng", "Họ tên", "Chức vụ", "Đơn vị", "Bàn số"])
DON_VI = ["Công ty TNHH Bao Bì Phú Lâm", "Công ty CP Thực phẩm Bến Tre Xanh",
          "Siêu thị Hòa Bình Mart", "Công ty TNHH Vận tải Sông Hàn",
          "Nhà sách Trí Việt", "Công ty CP Gạch men Đồng Nai"]
for i in range(18):
    xung, ten = nguoi()
    km.append([f"KM-{i + 1:02d}", xung, ten,
               rd.choice(["Giám đốc", "Phó Giám đốc", "Trưởng phòng Mua hàng"]),
               rd.choice(DON_VI), rd.randint(1, 6)])
for sh in (ws, km):
    for o in sh[1]:
        o.font = Font(bold=True)
wb.save("danh_sach.xlsx")

phong = [ws.cell(r, 6).value for r in range(2, ws.max_row + 1)]
print(f"danh_sach.xlsx, seed 2026 (dữ liệu giả lập, tên giả):")
print(f"  Sheet Khen thưởng: {ws.max_row - 1} dòng, {ws.max_column} cột")
print(f"  Sheet Khách mời:   {km.max_row - 1} dòng, {km.max_column} cột")
print("Bẫy cài sẵn trong sheet Khen thưởng:")
print("  dòng 17: bỏ trống Họ tên")
print("  dòng 40: dán trùng nguyên dòng 12 (cùng Mã NV)")
print("  dòng 8, 30: họ tên thừa dấu cách")
print(f"  {phong.count('Phòng Kinh doanh & Marketing')} dòng có ký tự & "
      "(Phòng Kinh doanh & Marketing)")
