"""Tạo dữ liệu đơn hàng GIẢ ĐỊNH (seed cố định) cho một shop gốm nhỏ:
hai file xuất đơn (sáng, chiều), mỗi dòng là một sản phẩm của một đơn."""
import random
from pathlib import Path

from openpyxl import Workbook

R = random.Random(38)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ",
      "Ngô", "Dương", "Lý", "Phan", "Trịnh", "Mai"]
DEM_NU, DEM_NAM = ["Thị", "Ngọc", "Thu", "Minh"], ["Văn", "Quốc", "Đức", "Minh"]
TEN_NU = ["Lan", "Hương", "Trang", "Thảo", "Linh", "Ngân", "Vy", "Hạnh"]
TEN_NAM = ["Hùng", "Nam", "Khoa", "Tuấn", "Phúc", "Bảo", "Long", "Duy"]
DUONG = ["Lê Lợi", "Trần Phú", "Nguyễn Trãi", "Hai Bà Trưng", "Lý Thường Kiệt",
         "Hoàng Diệu", "Phan Chu Trinh", "Nguyễn Du", "Bạch Đằng", "Hùng Vương"]
PHUONG = ["Phường Hòa Bình", "Phường Tân Thịnh", "Phường An Phú",
          "Xã Tân Lập", "Phường Thanh Xuân", "Phường Bình Minh", "Xã Phú Mỹ"]
TINH = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Hải Phòng", "Cần Thơ",
        "Khánh Hòa", "Lâm Đồng", "Nghệ An", "Bắc Ninh", "Đồng Nai"]
SAN_PHAM = [("Cốc gốm men lam", 85_000), ("Đĩa gốm 20 cm", 120_000),
            ("Bát cơm men rạn", 65_000), ("Bình hoa dáng cao", 245_000),
            ("Bộ ấm chén 6 món", 520_000), ("Lọ cắm bút", 75_000),
            ("Bộ 4 đĩa lót ly", 98_000), ("Khay trà gỗ", 185_000)]
GHI_CHU = ["", "", "", "", "Giao giờ hành chính", "Gọi trước 15 phút",
           "Gói quà giúp mình", "Để ở bảo vệ tòa nhà"]
TIEU_DE = ["Mã đơn", "Ngày đặt", "Người nhận", "Số điện thoại", "Địa chỉ",
           "Sản phẩm", "SL", "Đơn giá", "Thanh toán", "Ghi chú"]


def ten():
    nu = R.random() < 0.6
    dem = R.choice(DEM_NU if nu else DEM_NAM)
    return f"{R.choice(HO)} {dem} {R.choice(TEN_NU if nu else TEN_NAM)}"


def sdt():
    return R.choice(["03", "05", "07", "08", "09"]) + "".join(
        str(R.randint(0, 9)) for _ in range(8))


def dia_chi():
    so = f"{R.randint(1, 299)}"
    if R.random() < 0.25:   # địa chỉ chung cư, dài hơn
        so = (f"Căn hộ {R.randint(3, 25)}.{R.randint(1, 20):02d}, tòa "
              f"{R.choice('ABCS')}{R.randint(1, 6)}, khu dân cư "
              f"{R.choice(['Sông Xanh', 'Hồng Phát', 'Bình Minh'])}, số {so}")
    return f"{so} đường {R.choice(DUONG)}, {R.choice(PHUONG)}, {R.choice(TINH)}"


don = []
for i in range(1, 53):
    d = {"Mã đơn": f"MA{1200 + i}", "Ngày đặt": "21/12/2026",
         "Người nhận": ten(), "Số điện thoại": sdt(), "Địa chỉ": dia_chi(),
         "Thanh toán": "COD" if R.random() < 0.65 else "Chuyển khoản",
         "Ghi chú": R.choice(GHI_CHU)}
    so_mon = R.choices([1, 2, 3], [5, 3, 2])[0]
    d["hang"] = [(sp, gia, R.choices([1, 2, 3], [6, 3, 1])[0])
                 for sp, gia in R.sample(SAN_PHAM, so_mon)]
    don.append(d)

# --- Cài sẵn các lỗi hay gặp trong file xuất đơn ---
for i in (2, 9, 17, 25, 40):           # ô số điện thoại bị lưu thành SỐ
    don[i]["Số điện thoại"] = int(don[i]["Số điện thoại"])
for i in (5, 21, 33):                  # khách gõ kiểu +84 có dấu cách
    s = don[i]["Số điện thoại"]
    don[i]["Số điện thoại"] = f"+84 {s[1:4]} {s[4:7]} {s[7:]}"
for i in (12, 29, 46):                 # có dấu chấm
    s = don[i]["Số điện thoại"]
    don[i]["Số điện thoại"] = f"{s[:4]}.{s[4:7]}.{s[7:]}"
don[36]["Số điện thoại"] = don[36]["Số điện thoại"][:9]   # thiếu 1 số
don[44]["Địa chỉ"] = ""                                   # quên địa chỉ
dai = don[19]["Địa chỉ"] + " (gần chợ, hẻm xe hơi vào được, giao sau 17h)"
don[19]["Địa chỉ"] = dai + ", " + dai                     # dán địa chỉ 2 lần
don[7]["Địa chỉ"] = ("Căn hộ 18.06, tòa S3, khu dân cư Bình Minh, số 120 "
                     "đường Nguyễn Trãi, Phường Thanh Xuân, Hà Nội")


def ghi_file(ten_file, cac_don):
    wb = Workbook()
    ws = wb.active
    ws.title = "Đơn hàng"
    ws.append(TIEU_DE)
    so_dong = 0
    for d in cac_don:
        for sp, gia, sl in d["hang"]:
            ws.append([d["Mã đơn"], d["Ngày đặt"], d["Người nhận"],
                       d["Số điện thoại"], d["Địa chỉ"], sp, sl, gia,
                       d["Thanh toán"], d["Ghi chú"]])
            so_dong += 1
    Path(ten_file).parent.mkdir(exist_ok=True)
    wb.save(ten_file)
    return so_dong


sang = ghi_file("don_hang/don_sang.xlsx", don[:30])
chieu = ghi_file("don_hang/don_chieu.xlsx", don[26:])   # 4 đơn bị xuất lại
print(f"don_sang.xlsx : {sang} dòng sản phẩm, đơn MA1201 đến MA1230")
print(f"don_chieu.xlsx: {chieu} dòng sản phẩm, đơn MA1227 đến MA1252")
print("Lỗi cài sẵn (dữ liệu giả định, seed 38):")
print("  4 đơn có trong cả hai file (MA1227 đến MA1230)")
print("  5 SĐT bị lưu thành số, mất số 0 ở đầu")
print("  3 SĐT dạng +84, 3 SĐT có dấu chấm, 1 SĐT thiếu số")
print("  1 đơn quên địa chỉ, 1 địa chỉ bị dán 2 lần")

# File của một kênh bán khác: cột điện thoại mang tên khác
wb = Workbook()
ws = wb.active
ws.append([("SĐT người nhận" if c == "Số điện thoại" else c) for c in TIEU_DE])
for d in don[:3]:
    sp, gia, _ = d["hang"][0]
    ws.append([d["Mã đơn"], d["Ngày đặt"], d["Người nhận"],
               str(d["Số điện thoại"]), d["Địa chỉ"], sp, 1, gia,
               d["Thanh toán"], d["Ghi chú"]])
Path("kenh_khac").mkdir(exist_ok=True)
wb.save("kenh_khac/don_kenh_khac.xlsx")
