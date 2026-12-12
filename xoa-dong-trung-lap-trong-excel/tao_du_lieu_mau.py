"""Tạo danh bạ khách hàng giả lập (seed cố định) có cài sẵn các kiểu dòng trùng.

Ghi ra danh_ba_khach_hang.xlsx và dap_an.json (đáp án để đối chiếu sau này).
"""
import json
import random
from datetime import datetime, timedelta

from openpyxl import Workbook

from chuan_hoa import bo_dau

rng = random.Random(2026)

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
      "Đặng", "Bùi", "Đỗ", "Ngô", "Dương", "Lý"]
DEM_NAM = ["Văn", "Đức", "Minh", "Quốc", "Hữu", "Thành", "Gia", "Tuấn"]
DEM_NU = ["Thị", "Ngọc", "Thu", "Thanh", "Kim", "Mỹ", "Phương", "Hồng"]
TEN_NAM = ["Hùng", "Dũng", "Nam", "Long", "Phúc", "Khoa", "Bình", "Sơn",
           "Hải", "Thắng", "Đạt", "Trung", "Quang", "Tâm", "Việt", "Huy"]
TEN_NU = ["Lan", "Hoa", "Mai", "Hạnh", "Thảo", "Linh", "Trang", "Ngân",
          "Yến", "Hương", "Nhung", "Oanh", "Vy", "Chi", "Dung", "Hà"]
TINH = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Cần Thơ", "Hải Phòng"]
TEN_MIEN = ["gmail.com", "outlook.com", "yahoo.com", "congtyabc.vn"]
# Hai người khác nhau, chỉ khác một âm tiết cuối (dùng làm "bẫy")
TEN_GAN = {"Hùng": "Hưng", "Lan": "Lam", "Hoa": "Hòa", "Hà": "Hạ",
           "Bình": "Bính", "Vy": "Vi", "Trang": "Trân", "Dung": "Dũng"}
NGAY_DAU = datetime(2025, 1, 1)
NGAY_CUOI = datetime(2026, 6, 30)

so_dien_thoai, ten_da_dung, email_da_dung = set(), set(), set()


def sdt_moi():
    while True:
        dau = rng.choice(["090", "091", "093", "094", "097", "098", "032",
                          "035", "078", "083"])
        s = dau + "".join(rng.choice("0123456789") for _ in range(7))
        if s not in so_dien_thoai:
            so_dien_thoai.add(s)
            return s


def email_moi(ten):
    am = ten.split()
    goc = bo_dau(am[-1]).lower() + "." + "".join(bo_dau(a)[0].lower()
                                                for a in am[:-1])
    while True:
        e = f"{goc}{rng.randint(1, 99)}@{rng.choice(TEN_MIEN)}"
        if e not in email_da_dung:
            email_da_dung.add(e)
            return e


def ngay_ngau_nhien():
    return NGAY_DAU + timedelta(days=rng.randint(0, 500))


def ngay_lech(ngay, thap, cao):
    return min(ngay + timedelta(days=rng.randint(thap, cao)), NGAY_CUOI)


def tao_nguoi(ten=None):
    if ten is None:
        while True:
            nam = rng.random() < 0.5
            ten = " ".join([rng.choice(HO),
                            rng.choice(DEM_NAM if nam else DEM_NU),
                            rng.choice(TEN_NAM if nam else TEN_NU)])
            if ten not in ten_da_dung:
                break
    ten_da_dung.add(ten)
    return {"ten": ten, "sdt": sdt_moi(),
            "email": email_moi(ten) if rng.random() > 0.1 else "",
            "tinh": rng.choice(TINH), "ngay": ngay_ngau_nhien()}


# ---- 1) 300 khách hàng khác nhau
nguoi = [tao_nguoi() for _ in range(300)]
for i, p in enumerate(nguoi):
    p["id"] = i + 1
da_co_ma = [0]
dong = []  # mỗi phần tử: dict gồm dữ liệu một dòng + nhãn đáp án


def them(p, loai, ma=None, **doi):
    """Thêm một dòng của người p, ghi đè các cột trong doi."""
    if ma is None:
        da_co_ma[0] += 1
        ma = f"KH{da_co_ma[0]:04d}"
    d = {"ma": ma, "ten": p["ten"], "sdt": p["sdt"], "email": p["email"],
         "tinh": p["tinh"], "ngay": p["ngay"], "nguoi": p["id"],
         "nhom": p["id"], "loai": loai}
    d.update(doi)
    dong.append(d)
    return d


for p in nguoi:
    them(p, "goc")
# 3 người không có SĐT
for p in nguoi[:3]:
    for d in dong:
        if d["nguoi"] == p["id"]:
            d["sdt"] = ""
            p["sdt"] = ""

# ---- 2) Bẫy: hai NGƯỜI KHÁC NHAU nhưng tên gần giống (không được xóa)
chon_bay, so_bay = [], 0
for p in nguoi[3:]:
    am = p["ten"].split()
    moi = " ".join(am[:-1] + [TEN_GAN.get(am[-1], "")]) if am[-1] in TEN_GAN else ""
    if moi and moi not in ten_da_dung and so_bay < 8:
        chon_bay.append(p["id"])
        q = tao_nguoi(moi)
        q["tinh"] = p["tinh"]
        q["id"] = 1000 + so_bay
        them(q, "bay_ten_gan")
        so_bay += 1
dung_roi = set(chon_bay) | {1, 2, 3}

# ---- 3) Bẫy: cha con cùng tên, dùng chung số, email khác nhau
co_email = [p for p in nguoi if p["id"] not in dung_roi and p["email"]]
rng.shuffle(co_email)
for k, p in enumerate(co_email[:4]):
    # người thứ hai là NGƯỜI KHÁC (nguoi mới), nhưng cùng nhóm nghi trùng
    them(p, "xung_dot", email=email_moi(p["ten"]), nguoi=3000 + k,
         ngay=ngay_lech(p["ngay"], -90, 90))
    dung_roi.add(p["id"])

# ---- 4) Các kiểu trùng cần xóa tự động
con_lai = [p for p in nguoi if p["id"] not in dung_roi]
rng.shuffle(con_lai)
kho = iter(con_lai)

for _ in range(12):  # sao chép y hệt cả dòng (kể cả mã)
    p = next(kho)
    g = next(d for d in dong if d["nguoi"] == p["id"] and d["loai"] == "goc")
    them(p, "y_het", ma=g["ma"])

KIEU_DAU_CACH = [lambda t: " " + t, lambda t: t + " ",
                 lambda t: t.replace(" ", "  ", 1),
                 lambda t: t.replace(" ", " ", 1), lambda t: t + "\t"]
for k in range(18):
    p = next(kho)
    them(p, "dau_cach", ten=KIEU_DAU_CACH[k % 5](p["ten"]),
         email=p["email"] + (" " if k % 3 == 0 and p["email"] else ""),
         ngay=ngay_lech(p["ngay"], -60, 150))

for k in range(15):
    p = next(kho)
    them(p, "hoa_thuong", ten=p["ten"].upper() if k % 2 else p["ten"].lower(),
         email=p["email"].upper() if k % 2 == 0 else p["email"],
         ngay=ngay_lech(p["ngay"], -60, 150))

for k in range(14):
    p = next(kho)
    them(p, "bo_dau", ten=bo_dau(p["ten"]), ngay=ngay_lech(p["ngay"], -60, 150))


def kieu_sdt(s, k):
    kieu = k % 5
    if kieu == 0:
        return f"+84 {s[1:4]} {s[4:7]} {s[7:]}"
    if kieu == 1:
        return f"{s[:4]}.{s[4:7]}.{s[7:]}"
    if kieu == 2:
        return f"{s[:4]} {s[4:7]} {s[7:]}"
    if kieu == 3:
        return int(s)  # ô số: Excel làm mất số 0 đầu
    return "84" + s[1:]


for k in range(16):
    p = next(kho)
    them(p, "kieu_sdt", sdt=kieu_sdt(p["sdt"], k),
         ngay=ngay_lech(p["ngay"], -60, 150))

# bản sao thiếu email, nhưng ngày MỚI hơn bản đầy đủ
for _ in range(8):
    while True:
        p = next(kho)
        if p["email"]:
            break
    them(p, "thieu_o", email="", ngay=ngay_lech(p["ngay"], 30, 200))

# ---- 5) Nghi trùng: tên gõ sai một chữ, SĐT đúng hoặc sai một chữ số
for k in range(10):
    while True:
        p = next(kho)
        if p["email"] and p["sdt"]:
            break
    vi_tri = [i for i, c in enumerate(p["ten"])
              if c.isascii() and c.isalpha() and i > 0 and p["ten"][i - 1] != " "]
    i = rng.choice(vi_tri)
    ten_sai = p["ten"][:i] + p["ten"][i + 1:]
    sdt = p["sdt"]
    if k % 2:
        j = rng.randrange(3, 10)
        sdt = sdt[:j] + str((int(sdt[j]) + 3) % 10) + sdt[j + 1:]
    them(p, "gan_dung", ten=ten_sai, sdt=sdt,
         ngay=ngay_lech(p["ngay"], -60, 150))

# ---- 6) Xáo trộn rồi ghi file Excel
rng.shuffle(dong)
wb = Workbook()
ws = wb.active
ws.title = "Danh bạ"
ws.append(["Mã KH", "Họ tên", "SĐT", "Email", "Tỉnh/Thành", "Ngày cập nhật"])
for d in dong:
    ws.append([d["ma"], d["ten"], d["sdt"] or None, d["email"] or None,
               d["tinh"], d["ngay"]])
    ws.cell(ws.max_row, 6).number_format = "dd/mm/yyyy"
wb.save("danh_ba_khach_hang.xlsx")

dap_an = [{"dong": i + 2, "nguoi": d["nguoi"], "nhom": d["nhom"],
           "loai": d["loai"]}
          for i, d in enumerate(dong)]
json.dump(dap_an, open("dap_an.json", "w"), ensure_ascii=False)

dem = {}
for d in dong:
    dem[d["loai"]] = dem.get(d["loai"], 0) + 1
print(f"Đã tạo danh_ba_khach_hang.xlsx: {len(dong)} dòng, 6 cột")
khac_nhau = dem["goc"] + dem["bay_ten_gan"] + dem["xung_dot"]
print(f"  Số khách hàng thật sự khác nhau: {khac_nhau}")
print("Dòng trùng cài sẵn (cần xóa tự động):")
print(f"  Sao chép y hệt        {dem['y_het']:>3}")
print(f"  Khác dấu cách         {dem['dau_cach']:>3}")
print(f"  Khác hoa thường       {dem['hoa_thuong']:>3}")
print(f"  Gõ thiếu dấu          {dem['bo_dau']:>3}")
print(f"  Khác kiểu gõ SĐT      {dem['kieu_sdt']:>3}")
print(f"  Bản sao thiếu email   {dem['thieu_o']:>3}")
tong_trung = sum(dem[k] for k in ("y_het", "dau_cach", "hoa_thuong", "bo_dau",
                                  "kieu_sdt", "thieu_o"))
print(f"  Cộng                  {tong_trung:>3}")
print("Dòng chỉ nên báo để người xem, không xóa:")
print(f"  Tên gõ sai, nghi trùng   {dem['gan_dung']:>2}")
print(f"  Cùng tên, cùng SĐT, email khác {dem['xung_dot']:>2}")
print(f"  Hai người tên gần giống  {dem['bay_ten_gan']:>2}")
