"""Tạo dữ liệu mẫu: file đơn hàng tháng 11/2026 của một công ty giả định.

Mỗi đơn hàng là MỘT dòng. Cột Mã hàng và cột Số lượng chứa nhiều giá trị
trong cùng một ô, được gõ theo nhiều kiểu khác nhau như ngoài đời.
Dữ liệu tổng hợp, seed cố định: chạy lại luôn ra đúng như vậy.
"""
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

rng = random.Random(1126)

# Danh mục hàng của "Công ty TNHH Vật tư điện Phú Gia" (giả định)
DANH_MUC = [
    ("BD-101", "Bóng LED tròn 9W", "cái", 45000),
    ("BD-102", "Bóng LED tròn 12W", "cái", 55000),
    ("BD-115", "Bóng LED tuýp 1,2m 18W", "cái", 89000),
    ("BD-120", "Đèn ốp trần 24W", "cái", 265000),
    ("DY-201", "Dây đơn 1,5mm (cuộn 100m)", "cuộn", 620000),
    ("DY-202", "Dây đơn 2,5mm (cuộn 100m)", "cuộn", 980000),
    ("DY-210", "Dây đôi 2x1,5mm (cuộn 100m)", "cuộn", 1150000),
    ("CT-301", "Công tắc đơn", "cái", 25000),
    ("CT-302", "Công tắc đôi", "cái", 39000),
    ("CT-310", "Công tắc cảm ứng 1 nút", "cái", 320000),
    ("OC-401", "Ổ cắm đôi 3 chấu", "cái", 48000),
    ("OC-405", "Ổ cắm có cổng USB", "cái", 185000),
    ("OC-420", "Ổ cắm kéo dài 4 lỗ 3m", "cái", 135000),
    ("AT-501", "Aptomat 1 pha 16A", "cái", 110000),
    ("AT-502", "Aptomat 1 pha 32A", "cái", 125000),
    ("AT-510", "Cầu dao chống giật 2P 40A", "cái", 690000),
    ("MN-601", "Mặt nạ 2 lỗ", "cái", 12000),
    ("MN-602", "Mặt nạ 3 lỗ", "cái", 12000),
]
KHACH = ["Cửa hàng điện Minh Tâm", "Điện nước Thu Hà", "Vật tư điện Quang Vinh",
         "Điện dân dụng Kim Ngân", "Cửa hàng Ngọc Lan", "Điện nước Phúc An",
         "Vật tư Thành Đạt", "Cửa hàng điện Hải Yến", "Điện nước Tâm Đức",
         "Vật tư điện Bình Minh"]
NHAN_VIEN = ["Lê Thu Trang", "Phạm Minh Đức", "Ngô Hải Yến", "Đỗ Văn Khoa"]
SO_DON = 150

ma_hop_le = [m for m, *_ in DANH_MUC]
don = []
for _ in range(SO_DON):
    n = rng.choices([1, 2, 3, 4, 5], [30, 30, 22, 12, 6])[0]
    ma = rng.sample(ma_hop_le, n)
    sl = [rng.randint(1, 5) if m.startswith("DY")
          else rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 24, 30])
          for m in ma]
    ngay = date(2026, 11, 1) + timedelta(days=rng.randint(0, 29))
    don.append({"ngay": ngay, "khach": rng.choice(KHACH),
                "nv": rng.choice(NHAN_VIEN), "ma": ma, "sl": sl,
                "kieu": "phẩy", "ghi_chu": ""})
don.sort(key=lambda d: d["ngay"])
for k, d in enumerate(don, 1):
    d["ma_don"] = f"DH11-{k:03d}"

# Cài sẵn các kiểu gõ hay gặp (mỗi đơn nhiều mã chỉ dính một kiểu)
nhieu = [d for d in don if len(d["ma"]) > 1]
rng.shuffle(nhieu)
SO_KIEU = [("chấm phẩy", 16), ("xuống dòng", 12), ("liền", 14),
           ("dư phẩy", 6), ("viết thường", 7), ("lệch", 4), ("gõ sai", 3)]
vi_tri = 0
for kieu, so in SO_KIEU:
    for d in nhieu[vi_tri:vi_tri + so]:
        d["kieu"] = kieu
    vi_tri += so
mot_ma = [d for d in don if len(d["ma"]) == 1]
for d in rng.sample(mot_ma, 3):
    d["ma"], d["sl"], d["kieu"], d["ghi_chu"] = [], [], "hủy", "Khách hủy đơn"


def ghi_o(gia_tri, kieu):
    """Ghép danh sách thành MỘT ô chữ theo đúng kiểu gõ của người nhập."""
    if kieu == "chấm phẩy":
        return "; ".join(gia_tri)
    if kieu == "xuống dòng":
        return "\n".join(gia_tri)          # Alt+Enter trong Excel
    if kieu == "liền":
        return ",".join(gia_tri)
    if kieu == "dư phẩy":
        return ", ".join(gia_tri) + ", "
    return ", ".join(gia_tri)


wb = Workbook()
ws = wb.active
ws.title = "Đơn hàng"
ws.append(["Ngày", "Mã đơn", "Khách hàng", "Nhân viên bán", "Mã hàng",
           "Số lượng", "Ghi chú"])
for d in don:
    ma = list(d["ma"])
    sl = [str(x) for x in d["sl"]]
    if d["kieu"] == "gõ sai":           # gõ nhầm số 0 thành chữ O
        k = rng.randrange(len(ma))
        ma[k] = ma[k].replace("0", "O", 1) if "0" in ma[k] else ma[k][:-1]
    if d["kieu"] == "lệch":             # quên gõ số lượng của mã cuối
        sl = sl[:-1]
    if d["kieu"] == "hủy":
        o_ma, o_sl = None, None
    elif len(ma) == 1:
        o_ma, o_sl = ma[0], d["sl"][0]  # một mã: ô số lượng là ô số
    else:
        o_ma, o_sl = ghi_o(ma, d["kieu"]), ghi_o(sl, d["kieu"])
        if d["kieu"] == "viết thường":
            o_ma = o_ma.lower()
    ws.append([d["ngay"], d["ma_don"], d["khach"], d["nv"], o_ma, o_sl,
               d["ghi_chu"] or None])
    ws.cell(ws.max_row, 1).number_format = "DD/MM/YYYY"
    if d["kieu"] == "xuống dòng":
        for c in (5, 6):
            ws.cell(ws.max_row, c).alignment = Alignment(wrap_text=True)
for o in ws[1]:
    o.font = Font(bold=True)
Path("du_lieu").mkdir(exist_ok=True)
wb.save("du_lieu/don_hang_T11_2026.xlsx")

wb2 = Workbook()
ws2 = wb2.active
ws2.title = "Danh mục"
ws2.append(["Mã hàng", "Tên hàng", "Đơn vị", "Đơn giá"])
for dong in DANH_MUC:
    ws2.append(list(dong))
wb2.save("du_lieu/danh_muc_hang.xlsx")


def so_vn(n):
    return f"{n:,}".replace(",", ".")


con = [d for d in don if d["ma"]]
dem = {k: sum(d["kieu"] == k for d in don) for k, _ in SO_KIEU}
print("Đã tạo du_lieu/don_hang_T11_2026.xlsx (sheet Đơn hàng)")
print(f"  {SO_DON} đơn hàng, mỗi đơn 1 dòng, từ 01/11 đến 30/11/2026")
print(f"  {sum(len(d['ma']) > 1 for d in don)} đơn có từ 2 mã hàng trở lên"
      " trong cùng 1 ô")
print(f"  {len(don) - len(con)} đơn đã hủy, ô Mã hàng để trống")
print(f"  Tổng cộng {so_vn(sum(len(d['ma']) for d in con))} mã hàng"
      " nằm trong các ô")
print("Các kiểu gõ cài sẵn (giống file nhập tay ngoài đời):")
print(f"  phẩy có dấu cách: {sum(d['kieu'] == 'phẩy' and len(d['ma']) > 1 for d in don)}"
      f" · phẩy liền: {dem['liền']} · chấm phẩy: {dem['chấm phẩy']}")
print(f"  xuống dòng trong ô (Alt+Enter): {dem['xuống dòng']}"
      f" · dư dấu phẩy cuối: {dem['dư phẩy']}")
print(f"  mã viết thường: {dem['viết thường']}"
      f" · số mã khác số số lượng: {dem['lệch']}"
      f" · mã gõ sai: {dem['gõ sai']}")
print(f"Đã tạo du_lieu/danh_muc_hang.xlsx: {len(DANH_MUC)} mã hàng")
