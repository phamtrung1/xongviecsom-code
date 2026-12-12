"""Tạo 2 file danh sách khách hàng giả lập (seed cố định) kèm lỗi hay gặp.

Mỗi dòng đều biết trước là của "khách thật" nào (ghi vào dap_an.json),
để lát nữa đối chiếu xem script tạo mã có đúng không.
"""
import json
import random
import unicodedata
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

rnd = random.Random(2611)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
      "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
DEM_NAM = ["Văn", "Hữu", "Minh", "Quốc", "Đức"]
DEM_NU = ["Thị", "Ngọc", "Thu", "Thanh", "Kim"]
TEN_NAM = ["An", "Bình", "Dũng", "Hải", "Hùng", "Khoa", "Long", "Nam",
           "Phúc", "Quân", "Sơn", "Tuấn", "Việt", "Đạt", "Đông", "Cường"]
TEN_NU = ["An", "Châu", "Giang", "Hà", "Lan", "Linh", "Mai", "Nhung",
          "Oanh", "Thảo", "Trang", "Uyên", "Yến", "Hạnh", "Ngân", "Vy"]
TINH = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Cần Thơ", "Hải Phòng"]
DAU_SO = ["090", "091", "093", "097", "098", "086", "032"]

da_dung_sdt = set()
khach = []                      # danh sách "khách thật": {ten, sdt, tinh}


def sdt_moi():
    while True:
        s = rnd.choice(DAU_SO) + "".join(rnd.choice("0123456789")
                                         for _ in range(7))
        if s not in da_dung_sdt:
            da_dung_sdt.add(s)
            return s


def ten_moi(da_co):
    while True:
        if rnd.random() < 0.5:
            ten = [rnd.choice(HO), rnd.choice(DEM_NAM), rnd.choice(TEN_NAM)]
        else:
            ten = [rnd.choice(HO), rnd.choice(DEM_NU), rnd.choice(TEN_NU)]
        ten = " ".join(ten)
        if ten not in da_co:
            return ten


def them_khach(ten=None):
    if ten is None:
        ten = ten_moi({k["ten"] for k in khach})
    khach.append({"ten": ten, "sdt": sdt_moi(), "tinh": rnd.choice(TINH)})
    return len(khach) - 1


KIEU_TEN = ["dung", "viet_hoa_khong_dau", "tach_dau", "thua_cach",
            "viet_thuong"]
KIEU_SDT = ["dung", "dang_so", "cham", "cong_84", "cach"]


def bo_dau_tam(chu):
    """Bản bỏ dấu riêng của bộ tạo dữ liệu (không dùng chung lam_sach.py)."""
    chu = chu.replace("đ", "d").replace("Đ", "D")
    chu = unicodedata.normalize("NFD", chu)
    return "".join(k for k in chu if not unicodedata.combining(k))


def viet_ten(ten, kieu):
    if kieu == "viet_hoa_khong_dau":
        return bo_dau_tam(ten).upper()
    if kieu == "tach_dau":                       # dấu lưu rời khỏi chữ cái
        return unicodedata.normalize("NFD", ten)
    if kieu == "thua_cach":
        return " " + ten.replace(" ", "  ") + " "
    if kieu == "viet_thuong":
        return ten.lower()
    return ten


def viet_sdt(s, kieu):
    if kieu == "dang_so":                        # Excel đã cắt mất số 0 đầu
        return int(s)
    if kieu == "cham":
        return f"{s[:4]}.{s[4:7]}.{s[7:]}"
    if kieu == "cong_84":
        return f"+84 {s[1:4]} {s[4:7]} {s[7:]}"
    if kieu == "cach":
        return f"{s[:4]} {s[4:7]} {s[7:]}"
    return s


def dong_moi(pid, bien_the, sdt=None):
    k = khach[pid]
    if bien_the:
        kt, ks = rnd.choice(KIEU_TEN[1:]), rnd.choice(KIEU_SDT[1:])
        if rnd.random() < 0.5:
            kt = "dung"
        elif rnd.random() < 0.5:
            ks = "dung"
    else:
        kt = rnd.choices(KIEU_TEN, [70, 5, 5, 10, 10])[0]
        ks = rnd.choices(KIEU_SDT, [60, 20, 8, 6, 6])[0]
    ngay = date(2026, 1, 1) + timedelta(days=rnd.randrange(0, 28))
    return {"pid": pid, "kt": kt, "ks": ks, "ten": viet_ten(k["ten"], kt),
            "sdt": viet_sdt(sdt or k["sdt"], ks), "tinh": k["tinh"],
            "ngay": ngay}


def ghi_file(ten_file, dong, thang):
    rnd.shuffle(dong)
    bang = pd.DataFrame({
        "Họ tên": [d["ten"] for d in dong],
        "Số điện thoại": pd.Series([d["sdt"] for d in dong], dtype=object),
        "Tỉnh/thành": [d["tinh"] for d in dong],
        "Ngày đăng ký": [d["ngay"].replace(month=thang) for d in dong],
    })
    bang.to_excel(ten_file, index=False)
    return [d["pid"] for d in dong]


def thong_ke(ten_file, dong, so_khach, ghi_chu):
    n_ten = sum(d["kt"] != "dung" for d in dong)
    n_sdt = sum(d["ks"] != "dung" for d in dong)
    n_so = sum(d["ks"] == "dang_so" for d in dong)
    n_tach = sum(not unicodedata.is_normalized("NFC", d["ten"]) for d in dong)
    print(f"Tạo {ten_file}: {len(dong)} dòng, {so_khach} khách thật")
    print(f"  {ghi_chu}")
    print(f"  {n_ten} tên gõ lệch kiểu ({n_tach} có dấu lưu rời)")
    print(f"  {n_sdt} số điện thoại gõ lệch kiểu ({n_so} lưu dạng số)")


Path("du_lieu").mkdir(exist_ok=True)

# ---- Tháng 1: 300 khách, 6 cặp trùng họ tên khác SĐT, 27 dòng nhập lại
t1 = [them_khach() for _ in range(300)]
trung_ten = [them_khach(khach[p]["ten"]) for p in rnd.sample(t1, 6)]
t1 += trung_ten
dong1 = [dong_moi(p, False) for p in t1]
nhap_lai = rnd.sample(t1, 27)
dong1 += [dong_moi(p, True) for p in nhap_lai]
dap_an1 = ghi_file("du_lieu/khach_hang_T01.xlsx", dong1, 1)
thong_ke("khach_hang_T01.xlsx", dong1, len(t1),
         f"{len(trung_ten)} cặp trùng họ tên (khác SĐT), "
         f"{len(nhap_lai)} dòng nhập lại")

# ---- Tháng 2: 70 khách mới, 25 khách cũ quay lại, 4 dòng nhập lặp,
#      3 khách cũ đổi số điện thoại
t2 = [them_khach() for _ in range(70)]
quay_lai = rnd.sample(t1, 25)
doi_sdt = rnd.sample([p for p in t1 if p not in quay_lai], 3)
dong2 = [dong_moi(p, False) for p in t2]
dong2 += [dong_moi(p, True) for p in quay_lai]
dong2 += [dong_moi(p, True) for p in rnd.sample(t2, 4)]
dong2 += [dong_moi(p, False, sdt=sdt_moi()) for p in doi_sdt]
dap_an2 = ghi_file("du_lieu/khach_hang_T02.xlsx", dong2, 2)
thong_ke("khach_hang_T02.xlsx", dong2, len(t2) + len(doi_sdt),
         f"{len(t2)} khách mới, {len(quay_lai)} khách cũ quay lại, "
         f"{len(doi_sdt)} khách đổi SĐT")

Path("dap_an.json").write_text(json.dumps(
    {"T01": dap_an1, "T02": dap_an2, "doi_sdt": doi_sdt,
     "ten": [k["ten"] for k in khach]}, ensure_ascii=False))
print("Đã ghi dap_an.json (đáp án để đối chiếu, không phải đầu vào).")
