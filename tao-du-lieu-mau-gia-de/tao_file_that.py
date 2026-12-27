"""Tạo file ĐÓNG VAI "file thật của công ty": hồ sơ nhân sự và lương T11/2026.

Lưu ý: chính file này cũng là dữ liệu tổng hợp (seed cố định 2026), tên người,
số CCCD, số điện thoại, số tài khoản đều là giả. Trong video, nó đóng vai file
thật mà ta KHÔNG được đưa cho AI. File có sẵn vài chỗ "bẩn" như file thật:
lương lưu dạng chữ, phụ cấp bỏ trống, ghi chú chứa thông tin riêng tư.
"""
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

rd = random.Random(2026)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Quốc", "Ngọc", "Hữu", "Thanh"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hải", "Khoa", "Linh", "Nhung",
       "Oanh", "Phong", "Quân", "Sương", "Tâm", "Uyên", "Vinh"]
PHONG = ["Kinh doanh"] * 4 + ["Kế toán"] * 2 + ["Kho vận"] * 3 + \
        ["Hành chính – Nhân sự", "Kỹ thuật", "Kỹ thuật"]
CHI_NHANH = ["Hà Nội"] * 3 + ["Đà Nẵng"] + ["TP.HCM"] * 3
GHI_CHU = ["Đang tạm ứng 5 triệu, trừ dần", "Nghỉ thai sản từ 03/2026",
           "Chờ ký phụ lục tăng lương", "Đang khiếu nại về đánh giá KPI",
           "Có giấy khám sức khỏe đặc biệt", "Vợ làm cùng phòng kế toán"]
COT = ["Mã NV", "Họ tên", "CCCD", "Điện thoại", "Phòng ban", "Chi nhánh",
       "Loại HĐ", "Ngày vào làm", "Ngày hết hạn HĐ", "Lương cơ bản",
       "Phụ cấp", "Số tài khoản", "Ghi chú"]
so = lambda x: f"{x:,}".replace(",", ".")
so_chu = lambda n: "".join(rd.choice("0123456789") for _ in range(n))

dong = []
for i, ma in enumerate(rd.sample(range(1001, 1999), 120)):
    vao = date(2018, 1, 1) + timedelta(days=rd.randint(0, 3200))
    loai = rd.choices(["Thử việc", "Xác định thời hạn",
                       "Không xác định thời hạn"], [1, 5, 6])[0]
    if loai == "Thử việc":
        vao = date(2026, 10, 1) + timedelta(days=rd.randint(0, 60))
        het = vao + timedelta(days=60)
    elif loai == "Xác định thời hạn":
        het = date(2026, 11, 1) + timedelta(days=rd.randint(0, 700))
    else:
        het = None
    luong = rd.randrange(60, 281) * 100_000
    dong.append([
        f"NV{ma}",
        f"{rd.choice(HO)} {rd.choice(DEM)} {rd.choice(TEN)}",
        "0" + rd.choice(["01", "31", "48", "79", "92"]) + so_chu(9),
        rd.choice(["09", "03", "08", "07"]) + so_chu(8),
        rd.choice(PHONG), rd.choice(CHI_NHANH), loai, vao, het,
        luong,
        None if rd.random() < 0.2 else rd.choice([0, 500_000, 1_000_000,
                                                  1_500_000]),
        so_chu(rd.choice([10, 12, 13, 14])),
        rd.choice(GHI_CHU) if rd.random() < 0.15 else None,
    ])
# Giống file thật hay gặp: 5 ô lương bị gõ thành chữ "9.200.000"
for r in rd.sample(dong, 5):
    r[9] = so(r[9])

wb = Workbook()
ws = wb.active
ws.title = "Nhân sự T11"
ws.append(COT)
for r in dong:
    ws.append(r)
for cot in ("H", "I"):
    for o in ws[cot][1:]:
        o.number_format = "DD/MM/YYYY"
Path("du_lieu_that").mkdir(exist_ok=True)
wb.save("du_lieu_that/nhan_su_T11_2026.xlsx")

o_chu = sum(isinstance(r[9], str) for r in dong)
print("Đã tạo du_lieu_that/nhan_su_T11_2026.xlsx (ĐÓNG VAI file thật)")
print("(chính file này cũng là dữ liệu tổng hợp, seed 2026, tên giả)")
print(f"{len(dong)} nhân viên x {len(COT)} cột")
print(f"  Cột nhạy cảm : Họ tên, CCCD, Điện thoại, Số tài khoản, Ghi chú")
print(f"  Lương lưu dạng chữ : {o_chu} ô")
print(f"  Phụ cấp bỏ trống   : {sum(r[10] is None for r in dong)} ô")
print(f"  Có ghi chú riêng tư: {sum(r[12] is not None for r in dong)} dòng")
