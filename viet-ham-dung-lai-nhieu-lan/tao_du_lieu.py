"""Tạo 3 file CSV giả lập từ 3 bộ phận, mỗi nơi một kiểu cột và kiểu ghi tiền.
Số khởi tạo cố định 76, nên chạy lại ra đúng các con số này."""
import csv
import random
from pathlib import Path

rd = random.Random(76)
Path("du_lieu").mkdir(exist_ok=True)


def tien(x):                       # 12500000 -> "12.500.000"
    return f"{x:,}".replace(",", ".")


def ngay():                        # ngày bất kỳ trong tháng 11/2026
    return f"{rd.randint(1, 28):02d}/11/2026"


def ghi(ten, tieu_de, dong):
    with open(f"du_lieu/{ten}", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(tieu_de)
        w.writerows(dong)


# 1) Doanh thu chi nhánh: số tiền kèm chữ " đ", có ô trống và ô ghi "chưa có"
chi_nhanh = ["Hà Nội", "Đà Nẵng", "Cần Thơ", "Hải Phòng"]
dt = [[rd.choice(chi_nhanh), ngay(), tien(rd.randrange(2, 40) * 500000) + " đ"]
      for _ in range(60)]
for i in (7, 23, 41):
    dt[i][2] = ""
for i in (12, 50):
    dt[i][2] = "chưa có"
ghi("doanh_thu.csv", ["Chi nhánh", "Ngày", "Doanh thu"], dt)

# 2) Chi phí phòng ban: số tiền trần, không có đơn vị, có 2 ô "N/A"
phong = ["Kế toán", "Kinh doanh", "Kho", "Hành chính"]
cp = [[rd.choice(phong), ngay(), tien(rd.randrange(1, 30) * 250000)]
      for _ in range(50)]
for i in (5, 31):
    cp[i][2] = "N/A"
ghi("chi_phi.csv", ["Phòng ban", "Ngày", "Số tiền"], cp)

# 3) Nhập kho: số tiền kèm chữ " VNĐ", có 1 ô trống
kho = ["Kho Bắc", "Kho Trung", "Kho Nam"]
nk = [[rd.choice(kho), ngay(), tien(rd.randrange(4, 80) * 100000) + " VNĐ"]
      for _ in range(45)]
nk[19][2] = ""
ghi("nhap_kho.csv", ["Kho", "Ngày nhập", "Thành tiền"], nk)

print("Đã tạo 3 file trong thư mục du_lieu:")
print(f"  doanh_thu.csv  {len(dt):>3} dòng, tiền kiểu '12.500.000 đ'")
print(f"  chi_phi.csv    {len(cp):>3} dòng, tiền kiểu '1.250.000'")
print(f"  nhap_kho.csv   {len(nk):>3} dòng, tiền kiểu '3.400.000 VNĐ'")
print("Ô cài sẵn không đọc được: 5 ở doanh thu, 2 ở chi phí, 1 ở nhập kho")
