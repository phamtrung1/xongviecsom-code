"""Tạo file khách hàng GIẢ LẬP (seed cố định) có cài sẵn dữ liệu nhạy cảm."""
import csv
import json
import os
import random

rng = random.Random(66)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô"]
DEM = ["Văn", "Thị", "Minh", "Quốc", "Thanh", "Hữu", "Ngọc", "Gia"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hà", "Khánh", "Linh", "Mai",
       "Nam", "Oanh", "Phúc", "Quân", "Sơn", "Thảo", "Uyên", "Việt", "Yến"]
TEN_NGOAI = ["Hùng", "Lan", "Tâm", "Hoa", "Đạt", "Nhung", "Cường", "Vy"]
TP = ["Hà Nội", "Đà Nẵng", "TP. Hồ Chí Minh", "Cần Thơ", "Hải Phòng", "Huế"]
N = 80


def so(n):
    return "".join(rng.choice("0123456789") for _ in range(n))


def sdt():
    d = "0" + rng.choice("35789") + so(8)
    kieu = rng.choice(["lien", "cach", "quoc_te"])
    if kieu == "cach":
        return f"{d[:4]} {d[4:7]} {d[7:]}"
    return "+84 " + d[1:] if kieu == "quoc_te" else d


def cccd():
    return "0" + f"{rng.randint(1, 96):02d}" + str(rng.randint(0, 3)) + so(8)


def mst():
    return so(10) if rng.random() < 0.7 else so(10) + "-" + so(3)


def stk():
    return str(rng.randint(1, 9)) + so(rng.randint(9, 13))


def khoa():
    return "sk-demo" + "".join(rng.choice("abcdefghjkmnpqrstuvwxyz23456789")
                                for _ in range(20))


khach, ten_dung = [], set()
while len(khach) < N:
    ten = f"{rng.choice(HO)} {rng.choice(DEM)} {rng.choice(TEN)}"
    if ten not in ten_dung:
        ten_dung.add(ten)
        khach.append(ten)

MAU = ["sdt", "email_mst", "stk", "ten_co_cd", "ten_tro", "mat_khau", "api",
       "cccd", "dai_dien", "sach", "sach", "sach"]
dap_an = {"ten_ngoai": [], "dem": {}}
dem = dap_an["dem"]


def them(loai, n=1):
    dem[loai] = dem.get(loai, 0) + n


rows = []
for i, ten in enumerate(khach, 1):
    ma = f"KH{i:03d}"
    dt = sdt()
    email = f"khach{i:03d}@congty-mau.example"
    c, m, s = cccd(), mst(), stk()
    ngoai = rng.choice(TEN_NGOAI)
    mau = rng.choice(MAU)
    if mau == "sdt":
        gc = f"Gọi {sdt()} sau 17 giờ, hỏi báo giá đợt 2"
        them("Số điện thoại")
    elif mau == "email_mst":
        gc = f"Gửi hóa đơn về hoa.don{i}@congty-mau.example, MST {mst()}"
        them("Email")
        them("Mã số thuế")
    elif mau == "stk":
        gc = f"Hoàn tiền vào STK {stk()}, nội dung theo mã khách"
        them("Số tài khoản")
    elif mau == "ten_co_cd":
        gc = f"Khách quen của anh {ngoai}, giảm 5% đợt này"
        dap_an["ten_ngoai"].append({"dong": i - 1, "ten": ngoai, "co_chuc_danh": True})
    elif mau == "ten_tro":
        gc = f"Nhắn {ngoai} bên kho trước 15 giờ"
        dap_an["ten_ngoai"].append({"dong": i - 1, "ten": ngoai, "co_chuc_danh": False})
    elif mau == "mat_khau":
        gc = f"Mật khẩu: Kh@{so(4)}x, đã gửi qua Zalo"
        them("Mật khẩu / khóa API")
    elif mau == "api":
        gc = f"Khóa API hệ thống đặt hàng: {khoa()}"
        them("Mật khẩu / khóa API")
    elif mau == "cccd":
        gc = f"Đã đối chiếu CCCD {cccd()} khi ký hợp đồng"
        them("CCCD")
    elif mau == "dai_dien":
        gc = f"Người đại diện là {ten}, liên hệ {sdt()}"
        them("Số điện thoại")
    else:
        gc = rng.choice(["Giao giờ hành chính, không giao Chủ nhật",
                         "Khách cũ, thanh toán đúng hạn",
                         "Cần xuất hóa đơn cuối tháng"])
    rows.append([ma, ten, dt, email, c, m, s, rng.choice(TP),
                 rng.randrange(2_000_000, 90_000_000, 50_000), gc])

ghi_chu_dem = dict(dem)  # chỉ phần nằm trong ghi chú
for loai in ("Số điện thoại", "Email", "CCCD", "Số tài khoản", "Mã số thuế"):
    them(loai, N)  # mỗi khách có một giá trị ở cột riêng

os.makedirs("du_lieu", exist_ok=True)
cot = ["Mã KH", "Họ tên", "Điện thoại", "Email", "CCCD", "Mã số thuế",
       "Số tài khoản", "Thành phố", "Doanh số (đồng)", "Ghi chú"]
with open("du_lieu/khach_hang.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(cot)
    w.writerows(rows)
json.dump(dap_an, open("du_lieu/dap_an_cai_san.json", "w", encoding="utf-8"),
          ensure_ascii=False)

co_ghi_chu = sum(1 for r in rows if any(ch.isalpha() for ch in r[-1]))
print(f"Đã tạo du_lieu/khach_hang.csv: {len(rows)} khách, {len(cot)} cột")
print("Dữ liệu tổng hợp, seed 66: số, email, tên đều là giả")
print(f"Ghi chú tự do: {co_ghi_chu} dòng, trong đó cài sẵn:")
for loai, n in ghi_chu_dem.items():
    print(f"  {loai:<22}{n:>3} ô trong ghi chú")
print(f"  {'Tên người ngoài bảng':<22}{len(dap_an['ten_ngoai']):>3} ô trong ghi chú")
