"""Tạo dữ liệu GIẢ LẬP cho shop online "Nhà Mộc An" (đồ gia dụng):
danh mục 60 mã hàng và các dòng đơn hàng quý 3/2026 (01/07 - 30/09/2026).
Seed cố định nên chạy lại luôn ra đúng các con số này."""
import csv
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

random.seed(35)

SP = [  # (tên sản phẩm, nhóm hàng, giá bán, tỷ lệ giá vốn / giá bán)
    ("Hộp thủy tinh đựng thực phẩm 3 món", "Nhà bếp", 189000, 0.55),
    ("Bình giữ nhiệt 500ml", "Nhà bếp", 159000, 0.50),
    ("Khăn lau bếp sợi tre (5 cái)", "Vệ sinh", 69000, 0.45),
    ("Chảo chống dính 28cm", "Nhà bếp", 329000, 0.72),
    ("Kệ gia vị 2 tầng", "Lưu trữ", 249000, 0.52),
    ("Thớt gỗ me tây 30cm", "Nhà bếp", 219000, 0.48),
    ("Bộ dao inox 5 món", "Nhà bếp", 459000, 0.60),
    ("Túi zip bảo quản (50 cái)", "Lưu trữ", 49000, 0.40),
    ("Hộp cơm giữ nhiệt 2 tầng", "Nhà bếp", 279000, 0.55),
    ("Giỏ vải bố đựng đồ", "Lưu trữ", 129000, 0.42),
    ("Nồi chiên không dầu 5L", "Nhà bếp", 1290000, 0.82),
    ("Móc dán tường (10 cái)", "Lưu trữ", 39000, 0.35),
    ("Bàn chải cọ bồn rửa", "Vệ sinh", 45000, 0.38),
    ("Cốc sứ tráng men 350ml", "Nhà bếp", 89000, 0.45),
    ("Thảm chùi chân cotton", "Phòng tắm", 119000, 0.45),
    ("Kệ để giày 4 tầng", "Lưu trữ", 389000, 0.58),
    ("Bộ 6 hũ thủy tinh gia vị", "Nhà bếp", 179000, 0.50),
    ("Đèn ngủ gỗ cảm ứng", "Trang trí", 299000, 0.46),
    ("Rèm phòng tắm chống thấm", "Phòng tắm", 149000, 0.44),
    ("Ấm đun siêu tốc 1,7L", "Nhà bếp", 399000, 0.74),
    ("Cây lau nhà xoay 360 độ", "Vệ sinh", 349000, 0.62),
    ("Hộp mica đựng mỹ phẩm", "Lưu trữ", 159000, 0.40),
    ("Bình hoa gốm men rạn", "Trang trí", 259000, 0.42),
    ("Kệ góc nhà tắm", "Phòng tắm", 199000, 0.48),
    ("Khay đá silicon", "Nhà bếp", 59000, 0.40),
    ("Hộp muỗng đũa inox", "Nhà bếp", 139000, 0.50),
    ("Gối tựa sofa vải linen", "Trang trí", 169000, 0.44),
    ("Bộ cọ vệ sinh toilet", "Vệ sinh", 99000, 0.45),
    ("Máy xay sinh tố mini", "Nhà bếp", 549000, 0.70),
    ("Đồng hồ treo tường gỗ", "Trang trí", 359000, 0.50),
    ("Giá phơi đồ gấp gọn", "Lưu trữ", 449000, 0.60),
    ("Hộp khăn giấy gỗ", "Trang trí", 119000, 0.42),
    ("Bàn chải tre (4 cái)", "Phòng tắm", 59000, 0.40),
    ("Nến thơm sáp đậu nành", "Trang trí", 149000, 0.38),
    ("Khay úp bát inox 2 tầng", "Nhà bếp", 489000, 0.62),
    ("Tạp dề vải chống thấm", "Nhà bếp", 79000, 0.42),
    ("Thùng rác đạp chân 12L", "Vệ sinh", 229000, 0.55),
    ("Giỏ mây đựng đồ", "Lưu trữ", 189000, 0.46),
    ("Bộ lọc vòi sen", "Phòng tắm", 129000, 0.45),
    ("Hộp chia ngăn tủ lạnh", "Lưu trữ", 99000, 0.44),
    ("Chổi quét nhà lông mềm", "Vệ sinh", 89000, 0.48),
    ("Bộ 6 ly thủy tinh", "Nhà bếp", 239000, 0.52),
    ("Tranh canvas treo tường", "Trang trí", 329000, 0.40),
    ("Móc treo quần áo gỗ (10 cái)", "Lưu trữ", 119000, 0.45),
    ("Bình xịt tưới cây 1L", "Trang trí", 69000, 0.40),
    ("Khăn tắm cotton 70x140", "Phòng tắm", 159000, 0.50),
    ("Nồi lẩu điện đa năng", "Nhà bếp", 690000, 0.70),
    ("Rổ nhựa có nắp", "Nhà bếp", 49000, 0.42),
    ("Đế lót ly gỗ (6 cái)", "Trang trí", 79000, 0.38),
    ("Kệ sách mini để bàn", "Lưu trữ", 219000, 0.50),
    ("Gương trang điểm để bàn", "Phòng tắm", 189000, 0.46),
    ("Máy đánh trứng cầm tay", "Nhà bếp", 259000, 0.64),
    ("Thảm trải sàn bếp", "Nhà bếp", 199000, 0.48),
    ("Lồng bàn gấp gọn", "Nhà bếp", 99000, 0.45),
    ("Bộ khuôn bánh silicon", "Nhà bếp", 129000, 0.44),
    # 5 mã cuối: cài sẵn, cả quý không có ai mua
    ("Bộ nồi gang 3 món", "Nhà bếp", 1490000, 0.65),
    ("Đèn chùm mây tre", "Trang trí", 890000, 0.50),
    ("Tủ vải 3 buồng", "Lưu trữ", 590000, 0.55),
    ("Bồn ngâm chân gỗ", "Phòng tắm", 459000, 0.50),
    ("Máy hút bụi cầm tay", "Vệ sinh", 990000, 0.72),
]
CO_BAN = 55                          # 55 mã đầu có người mua
MA = [f"MA-{i:03d}" for i in range(1, len(SP) + 1)]
TRONG_SO = [1 / i ** 1.15 for i in range(1, CO_BAN + 1)]   # mã đầu bán chạy
CHAO = 3                             # MA-004: cài sẵn tỷ lệ hoàn hàng cao
BINH = 1                             # MA-002: đổi tên hiển thị từ 16/08
DOI_TEN = date(2026, 8, 16)
SO_DON, DAU, SO_NGAY = 3000, date(2026, 7, 1), 92

cac_ngay = sorted(DAU + timedelta(days=random.randrange(SO_NGAY))
                  for _ in range(SO_DON))
dong = []
for n, ngay in enumerate(cac_ngay, start=1):
    so_mon = random.choices([1, 2, 3], [70, 22, 8])[0]
    chon = set()
    while len(chon) < so_mon:
        chon.add(random.choices(range(CO_BAN), TRONG_SO)[0])
    p_hoan = 0.35 if CHAO in chon else 0.06
    r = random.random()
    tt = ("Hoàn hàng" if r < p_hoan else
          "Đã hủy" if r < p_hoan + 0.05 else "Giao thành công")
    for i in sorted(chon):
        ten = SP[i][0]
        if i == BINH and ngay >= DOI_TEN:
            ten = "Bình giữ nhiệt inox 500ml"
        sl = random.choices([1, 2, 3], [82, 14, 4])[0]
        dong.append([f"DH{n:05d}", ngay.strftime("%d/%m/%Y"), MA[i], ten, sl,
                     SP[i][2], tt])

# Tồn kho ngày 30/09: khoảng 0,6 - 1,6 tháng bán, cộng thêm một ít hàng dư
ban = Counter()
for d in dong:
    if d[6] == "Giao thành công":
        ban[d[2]] += d[4]
danh_muc = []
for i, (ten, nhom, gia, ty_le) in enumerate(SP):
    thang = ban[MA[i]] / 3
    du = random.randint(2, 12) if i < 30 else random.randint(4, 30)
    ton = (round(thang * random.uniform(0.6, 1.6)) + du
           if i < CO_BAN else random.randint(12, 40))
    danh_muc.append([MA[i], ten, nhom, gia, round(gia * ty_le, -3), ton])

Path("du_lieu").mkdir(exist_ok=True)
with open("du_lieu/don_hang_Q3_2026.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Mã đơn", "Ngày đặt", "Mã SP", "Tên sản phẩm", "Số lượng",
                "Đơn giá", "Trạng thái"])
    w.writerows(dong)
with open("du_lieu/danh_muc_san_pham.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Mã SP", "Tên sản phẩm", "Nhóm hàng", "Giá bán", "Giá vốn",
                "Tồn kho"])
    w.writerows(danh_muc)


def so(x):
    return f"{x:,}".replace(",", ".")


print('Shop giả lập "Nhà Mộc An": danh mục 60 mã hàng, 5 nhóm hàng')
print(f"Quý 3/2026: {so(SO_DON)} đơn, {so(len(dong))} dòng "
      "(mỗi dòng = 1 mã hàng trong 1 đơn)")
for tt, n in Counter(d[6] for d in dong).most_common():
    print(f"  {tt:<17}{so(n):>6} dòng")
print("Cài sẵn: 5 mã cả quý không có đơn nào (MA-056 đến MA-060)")
print("         MA-004 Chảo chống dính 28cm: tỷ lệ hoàn hàng cao")
print("         MA-002 đổi tên hiển thị từ 16/08/2026 (2 cách ghi tên)")
print("Đã ghi du_lieu/don_hang_Q3_2026.csv, du_lieu/danh_muc_san_pham.csv")
