"""So sánh 3 cách đặt giá cho cùng một sản phẩm giá vốn 100.000 đ trên Sàn A,
mục tiêu biên lợi nhuận 20%. Mỗi giá được bóc tách lại đủ phí để xem lãi thật."""
import csv
import math
from decimal import Decimal as D

from cong_thuc import boc_tach, gia_ban_toi_thieu, pt, so

GIA_VON, BIEN, SAN = 100_000, D("0.20"), "Sàn A"
cach = [
    ("Cộng 20% vào giá vốn", GIA_VON * (1 + BIEN)),
    ("Chia cho (1 - 20%), quên phí", GIA_VON / (1 - BIEN)),
    ("Công thức có tính phí sàn", gia_ban_toi_thieu(GIA_VON, BIEN, SAN)[0]),
]

print(f"Giá vốn {so(GIA_VON)} đ · {SAN} · mục tiêu biên {pt(BIEN, 0)}")
dong = []
for ten, gia in cach:
    gia = math.ceil(gia / 1000) * 1000
    chi_tiet, loi, bien = boc_tach(gia, GIA_VON, SAN)
    phi = sum(chi_tiet.values()) - GIA_VON
    dong.append([ten, so(gia), so(phi), so(loi), pt(bien)])
    print(f"  {ten:<30}bán {so(gia):>7}  phí {so(phi):>6}  "
          f"lãi {so(loi):>7}  biên {pt(bien)}")

with open("ba_cach.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Cách đặt giá", "Giá bán (đ)", "Tổng phí (đ)", "Lãi (đ)",
                "Biên thật"])
    w.writerows(dong)
print("Đã ghi ba_cach.csv")
