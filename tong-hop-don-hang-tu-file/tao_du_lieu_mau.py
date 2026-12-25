"""Tạo dữ liệu mẫu: file xuất đơn hàng của một shop online, 01/10 - 25/12/2026.

Dữ liệu là GIẢ, tạo ngẫu nhiên với seed cố định: chạy lại luôn ra y như cũ.
Cột và cách đặt tên trong file là minh họa, KHÔNG phải mẫu chính thức của sàn nào.
"""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import Workbook

rd = random.Random(1225)                        # seed cố định
THU_MUC = Path("du_lieu")
THU_MUC.mkdir(exist_ok=True)
for cu in THU_MUC.glob("*"):                    # xóa dữ liệu mẫu cũ (nếu có)
    cu.unlink()

# SKU: (tên, giá niêm yết, giá vốn, độ phổ biến)
SAN_PHAM = {
    "HT3N": ("Hộp cơm thủy tinh 3 ngăn", 129_000, 78_000, 14),
    "BGN5": ("Bình giữ nhiệt 500 ml", 189_000, 112_000, 12),
    "KT01": ("Khăn tắm cotton", 95_000, 52_000, 16),
    "MOC6": ("Móc dán tường (bộ 6)", 29_000, 12_000, 20),
    "COC1": ("Cốc sứ in hình", 45_000, 31_000, 24),
    "DEP2": ("Dép đi trong nhà", 69_000, 41_000, 15),
    "THOT": ("Thớt tre 30 cm", 79_000, 38_000, 10),
}
NGUONG_FREESHIP, PHI_SHIP_SHOP = 50_000, 14_000
TINH = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Cần Thơ", "Hải Phòng",
        "Nghệ An", "Bình Dương"]

# 3 lần xuất file, mỗi lần chồng lên lần trước 3 ngày
KHOANG = [(date(2026, 10, 1), date(2026, 10, 31)),
          (date(2026, 10, 29), date(2026, 11, 30)),
          (date(2026, 11, 28), date(2026, 12, 25))]
TEN_FILE = ["don_hang_2026_10.xlsx", "don_hang_2026_11.xlsx",
            "don_hang_2026_12.xlsx"]
NHAN = [  # nhãn trạng thái mỗi file
    {"hoan_thanh": "Hoàn thành", "huy": "Đã hủy",
     "tra_hang": "Trả hàng/Hoàn tiền", "dang_giao": "Đang giao"},
    {"hoan_thanh": "Hoàn thành", "huy": "Đã hủy",
     "tra_hang": "Trả hàng/Hoàn tiền", "dang_giao": "Đang giao"},
    {"hoan_thanh": "Đã hoàn thành", "huy": "Đã hủy",
     "tra_hang": "Trả hàng/Hoàn tiền", "dang_giao": "Đang vận chuyển"},
]
CUOI_DU_LIEU = date(2026, 12, 25)


def sku_lech(sku):
    """8% dòng bị gõ lệch SKU: viết thường hoặc thừa dấu cách."""
    x = rd.random()
    return sku.lower() if x < 0.04 else (sku + " " if x < 0.08 else sku)


# 1) Sinh đơn hàng thật
don_hang = []
ngay = date(2026, 10, 1)
while ngay <= CUOI_DU_LIEU:
    so_don = rd.randint(4, 7)
    if ngay in (date(2026, 11, 11), date(2026, 12, 12)):
        so_don *= 3                              # ngày sale lớn
    for _ in range(so_don):
        gio = datetime(ngay.year, ngay.month, ngay.day,
                       rd.randint(7, 23), rd.randint(0, 59), rd.randint(0, 59))
        n_dong = rd.choices([1, 2, 3], [70, 22, 8])[0]
        cac_sku = rd.sample(list(SAN_PHAM), n_dong)
        dong = []
        for sku in cac_sku:
            ten, gia, _, _ = SAN_PHAM[sku]
            he_so = rd.choice([1, 1, 1, 0.9]) if ngay.day in (11, 12) else 1
            dong.append({"sku": sku, "ten": ten, "sl": rd.choice(
                [1, 1, 1, 2, 2, 3]), "gia": round(gia * he_so / 1000) * 1000})
        hang = sum(d["sl"] * d["gia"] for d in dong)
        if ngay in (date(2026, 11, 11), date(2026, 12, 12)):
            voucher = rd.choice([10_000, 15_000, 20_000])
        elif hang >= 150_000:
            voucher = rd.choice([0, 10_000, 15_000])
        else:
            voucher = rd.choice([0, 0, 5_000, 10_000])
        cuoi = rd.choices(["hoan_thanh", "huy", "tra_hang"], [89, 6, 5])[0]
        stt = len(don_hang) + 1
        don_hang.append({
            "ma": f"{ngay:%y%m%d}{rd.choice('ABCDEFGHJKLMNPQRSTUVWXYZ')}"
                  f"{stt:04d}",                  # duy nhất theo số thứ tự
            "gio": gio, "dong": dong, "voucher": voucher,
            "ship": PHI_SHIP_SHOP if hang >= NGUONG_FREESHIP else 0,
            "tong": hang - voucher, "cuoi": cuoi,
            "nguoi_mua": f"khach_{rd.randint(1, 9999):04d}",
            "tinh": rd.choice(TINH)})
    ngay += timedelta(days=1)

# 2) Ghi 3 file xuất, kèm các lỗi cố tình cài vào
tk = {"dong": 0, "trung": 0, "o_tien_chu": 0, "o_gio_chu": 0, "sku_lech": 0,
      "don_nhieu_dong": 0, "dang_giao_cuoi": 0}
for k, (tu, den) in enumerate(KHOANG):
    wb = Workbook()
    ws = wb.active
    cot_gio = "Thời gian đặt" if k == 2 else "Ngày đặt hàng"
    cot_tong = "Tổng giá trị đơn hàng" if k == 2 else "Tổng thanh toán"
    ws.append(["Mã đơn hàng", cot_gio, "Trạng thái", "Người mua",
               "Tỉnh/Thành phố", "SKU", "Tên sản phẩm", "Số lượng",
               "Giá bán", "Mã giảm giá của shop", "Phí vận chuyển shop chịu",
               cot_tong])
    for d in don_hang:
        if not tu <= d["gio"].date() <= den:
            continue
        # đơn đặt trong 3 ngày cuối của khoảng xuất thì chưa kịp chốt
        moi = d["gio"].date() > den - timedelta(days=3)
        tt = "dang_giao" if (moi and d["cuoi"] != "huy") else d["cuoi"]
        for i, dg in enumerate(d["dong"]):
            if k == 0:
                gio = d["gio"]
            elif k == 1:
                gio = d["gio"].strftime("%Y-%m-%d %H:%M:%S")
                tk["o_gio_chu"] += 1
            else:
                gio = d["gio"].strftime("%d/%m/%Y %H:%M")
                tk["o_gio_chu"] += 1
            tien = [dg["gia"], d["voucher"], d["ship"], d["tong"]]
            if k == 2:                           # file tháng 12: tiền dạng chữ
                tien = ["₫" + f"{t:,}".replace(",", ".") for t in tien]
                tk["o_tien_chu"] += 4
            sku = sku_lech(dg["sku"])
            tk["sku_lech"] += sku != dg["sku"]
            ws.append([d["ma"], gio, NHAN[k][tt], d["nguoi_mua"], d["tinh"],
                       sku, dg["ten"], dg["sl"], tien[0], tien[1], tien[2],
                       tien[3]])
            tk["dong"] += 1
        tk["don_nhieu_dong"] += len(d["dong"]) > 1
        tk["dang_giao_cuoi"] += (k == 2 and tt == "dang_giao")
    wb.save(THU_MUC / TEN_FILE[k])

# dòng nằm trong 2 file = dòng của đơn đặt trong vùng chồng nhau
tk["trung"] = sum(
    len(d["dong"]) for d in don_hang for k in (1, 2)
    if KHOANG[k][0] <= d["gio"].date() <= KHOANG[k - 1][1])

# 3) Bảng giá vốn của shop (file riêng, do shop tự lập)
with open(THU_MUC / "gia_von.csv", "w", newline="", encoding="utf-8") as f:
    ghi = csv.writer(f)
    ghi.writerow(["SKU", "Tên sản phẩm", "Giá vốn"])
    for sku, (ten, _, von, _) in SAN_PHAM.items():
        ghi.writerow([sku, ten, von])


def vn(so):
    return f"{so:,}".replace(",", ".")


so_dong_don = sum(len(d["dong"]) for d in don_hang)
print(f"Đã tạo {len(TEN_FILE)} file đơn hàng và bảng giá vốn trong du_lieu")
print(f"Có {vn(len(don_hang))} đơn thật ({vn(so_dong_don)} dòng sản phẩm), "
      "01/10 - 25/12/2026")
print("Các điểm lộn xộn cố tình cài vào:")
print(f"  - {tk['don_nhieu_dong']} đơn có từ 2 sản phẩm: voucher, phí ship, "
      "tổng tiền")
print("    lặp lại ở mỗi dòng")
print(f"  - {vn(tk['dong'])} dòng trong file, nhiều hơn {vn(so_dong_don)} "
      f"dòng thật: {tk['trung']} dòng")
print("    nằm trong 2 file vì các lần xuất chồng nhau 3 ngày")
print(f"  - {vn(tk['o_gio_chu'])} ô thời gian và {vn(tk['o_tien_chu'])} ô "
      "tiền lưu dạng chữ")
print(f"  - {tk['sku_lech']} dòng gõ lệch SKU (chữ thường, thừa dấu cách)")
print("  - file tháng 12 đổi tên 2 cột; còn "
      f"{tk['dang_giao_cuoi']} đơn đang giao")
