"""Tạo file khách hàng giả lập như xuất từ phần mềm / copy từ web: có khoảng
trắng thừa, ký tự ẩn, xuống dòng trong ô. Dữ liệu tổng hợp, seed cố định."""
import random
import unicodedata
from datetime import date, timedelta

import openpyxl
import pandas as pd

rng = random.Random(95)
SO_DON_HANG = 900

NBSP = "\N{NO-BREAK SPACE}"
KY_TU_AN = ["\N{ZERO WIDTH SPACE}", "\N{LEFT-TO-RIGHT MARK}",
            "\N{ZERO WIDTH NO-BREAK SPACE}"]

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
      "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
DEM = ["Văn", "Thị", "Minh", "Quốc", "Ngọc", "Thanh", "Hữu", "Gia", "Đức",
       "Thu", "Bảo", "Kim"]
TEN = ["An", "Bình", "Châu", "Dũng", "Hà", "Hạnh", "Hiếu", "Khoa", "Lan",
       "Linh", "Long", "Mai", "Nam", "Phúc", "Quân", "Sơn", "Trang", "Tuấn",
       "Vy", "Yến"]
NGANH = ["Cơ khí", "Thực phẩm", "Vận tải", "Xây dựng", "Dệt may", "In ấn",
         "Điện lạnh", "Nội thất"]
TEN_RIENG = ["Hòa Phát Đạt", "Bình Minh", "Thành Công", "Việt Tiến",
             "Nam Long", "Sao Mai", "Hải Đăng", "Tân Phú", "An Khang",
             "Phú Gia", "Đại Lợi", "Kim Long"]
DUONG = ["Lê Lợi", "Nguyễn Huệ", "Trần Hưng Đạo", "Hai Bà Trưng",
         "Điện Biên Phủ", "Lý Thường Kiệt", "Phan Chu Trinh", "Võ Thị Sáu"]
TINH = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Cần Thơ", "Hải Phòng",
        "Bình Dương", "Đồng Nai", "Nghệ An"]
GHI_CHU = ["Gọi trước khi giao hàng", "Xuất hóa đơn công ty",
           "Khách quen, giảm giá 5%", "Thanh toán chuyển khoản",
           "Giao giờ hành chính", "Hẹn lại tuần sau"]

# Kiểu lỗi có thể cài vào từng cột (mỗi ô chữ bị cài tối đa một kiểu)
LOI_THEO_COT = {
    "Mã KH": ["dau_cuoi", "an"],
    "Họ tên": ["dau_cuoi", "nhieu_cach", "nbsp", "nfd"],
    "Công ty": ["dau_cuoi", "nhieu_cach", "nbsp", "tab", "nfd"],
    "Địa chỉ": ["dau_cuoi", "nhieu_cach", "nbsp", "xuong_dong", "nfd"],
    "Điện thoại": ["dau_cuoi", "an"],
    "Email": ["dau_cuoi", "an"],
    "Ghi chú": ["dau_cuoi", "nhieu_cach", "xuong_dong"],
}


def lam_ban(giatri, kieu):
    """Trả về chuỗi đã bị làm bẩn theo một kiểu lỗi."""
    tu = giatri.split(" ")
    if kieu == "dau_cuoi":
        return " " * rng.randint(0, 2) + giatri + " " * rng.randint(1, 2)
    if kieu == "nhieu_cach":
        i = rng.randrange(len(tu) - 1)
        return " ".join(tu[:i + 1]) + " " * rng.randint(2, 3) \
            + " ".join(tu[i + 1:])
    if kieu == "nbsp":
        i = rng.randrange(len(tu) - 1)
        return " ".join(tu[:i + 1]) + NBSP + " ".join(tu[i + 1:])
    if kieu == "tab":
        i = rng.randrange(len(tu) - 1)
        return " ".join(tu[:i + 1]) + "\t" + " ".join(tu[i + 1:])
    if kieu == "an":      # ký tự ẩn khi copy từ web: rộng 0, hướng chữ, BOM
        ky_tu = rng.choice(KY_TU_AN)
        return giatri + ky_tu if rng.random() < 0.5 else ky_tu + giatri
    if kieu == "xuong_dong":
        if ", " in giatri:
            return giatri.replace(", ", ",\n", rng.randint(1, 2))
        return giatri.replace(" ", "\n", 1)
    if kieu == "nfd":
        return unicodedata.normalize("NFD", giatri)
    raise ValueError(kieu)


def tao_khach(ma_so):
    return {
        "Mã KH": f"KH{ma_so:04d}",
        "Họ tên": f"{rng.choice(HO)} {rng.choice(DEM)} {rng.choice(TEN)}",
        "Công ty": f"Công ty TNHH {rng.choice(NGANH)} {rng.choice(TEN_RIENG)}",
        "Địa chỉ": (f"Số {rng.randint(1, 240)} {rng.choice(DUONG)}, "
                    f"Quận {rng.randint(1, 12)}, {rng.choice(TINH)}"),
        "Điện thoại": "09" + "".join(rng.choice("0123456789")
                                     for _ in range(8)),
        "Email": f"khach{ma_so}@congty{rng.randint(1, 40)}.example.vn",
        "Ghi chú": rng.choice(GHI_CHU) if rng.random() < 0.6 else None,
        "Doanh số (đồng)": rng.randint(5, 400) * 100_000,
        "Ngày tạo": date(2025, 1, 1) + timedelta(days=rng.randint(0, 600)),
    }


# 476 khách thật; 24 khách bị nhập lại lần hai (mã dính ký tự thừa)
khach = [tao_khach(i) for i in range(1, 477)]
ma_sach = [k["Mã KH"] for k in khach]          # chốt mã đúng chuẩn trước
dong = [dict(k) for k in khach]
da_lam_ban = 0
for k in rng.sample(khach, 24):
    ban_sao = dict(k)
    ban_sao["Mã KH"] = lam_ban(k["Mã KH"], rng.choice(["dau_cuoi", "an"]))
    ban_sao["_nhap_lai"] = True
    dong.append(ban_sao)
    da_lam_ban += 1
rng.shuffle(dong)

for d in dong:
    nhap_lai = d.pop("_nhap_lai", False)
    # vài ô ghi chú trông như trống nhưng thật ra chứa khoảng trắng
    if d["Ghi chú"] is None and rng.random() < 0.04:
        d["Ghi chú"] = rng.choice([" ", "  ", NBSP, "\n"])
        da_lam_ban += 1
    for cot, kieu_ok in LOI_THEO_COT.items():
        if (cot == "Mã KH" and nhap_lai) or not d[cot] \
                or d[cot].strip() != d[cot]:
            continue
        if rng.random() < 0.075:
            kieu = rng.choice(kieu_ok)
            if kieu in ("nhieu_cach", "nbsp", "tab") and " " not in d[cot]:
                kieu = "dau_cuoi"
            d[cot] = lam_ban(d[cot], kieu)
            da_lam_ban += 1

bang = pd.DataFrame(dong)
bang.to_excel("khach_hang_tu_phan_mem.xlsx", index=False,
              sheet_name="Khách hàng")

# Đơn hàng: dùng mã khách hàng SẠCH, như file lưu ở phần mềm kế toán
don = pd.DataFrame({
    "Số đơn": [f"DH{i:04d}" for i in range(1, SO_DON_HANG + 1)],
    "Mã KH": [rng.choice(ma_sach) for _ in range(SO_DON_HANG)],
})
don.to_csv("don_hang.csv", index=False)

so_o_chu = sum(isinstance(v, str) for d in dong for v in d.values())
print(f"pandas {pd.__version__}, openpyxl {openpyxl.__version__}")
print(f"Đã tạo khach_hang_tu_phan_mem.xlsx: {len(bang)} dòng x "
      f"{len(bang.columns)} cột")
print(f"Ô chữ: {so_o_chu}, ô số và ngày: {len(bang) * 2}")
print(f"Ô được cài sẵn lỗi: {da_lam_ban} (seed 95)")
print(f"Đã tạo don_hang.csv: {len(don)} dòng, mã khách hàng đúng chuẩn")
