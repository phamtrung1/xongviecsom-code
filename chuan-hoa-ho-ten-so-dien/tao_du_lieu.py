"""Tạo danh sách khách hàng GIẢ LẬP (seed cố định) với lỗi nhập liệu hay gặp,
kèm file đáp án để kiểm tra script chuẩn hóa. Tên, số, địa chỉ đều là giả."""
import csv
import random
import unicodedata as ud
from collections import Counter
from pathlib import Path

from openpyxl import Workbook

import quy_tac as qt
from chuan_hoa import dat_dau

rd = random.Random(606)
Path("du_lieu").mkdir(exist_ok=True)
loi = Counter()

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
      "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
DEM = {"nam": ["Văn", "Hữu", "Đức", "Minh", "Quốc", "Thanh", "Công"],
       "nữ": ["Thị", "Ngọc", "Thu", "Thanh", "Minh", "Kim"]}
TEN = {"nam": ["Hòa", "Khoa", "Tuấn", "Nam", "Hùng", "Phúc", "Duy", "Toàn",
               "Hải", "Long", "Quý", "Huy", "Bình", "Thắng"],
       "nữ": ["Thủy", "Thúy", "Thùy", "Hòa", "Lan", "Hương", "Ánh", "Ngân",
              "Trang", "Yến", "Loan", "Hạnh", "Xoan", "Vy"]}
HO_KEP = [("Tôn Nữ Minh Thư", "nữ"), ("Tôn Thất Bảo", "nam")]
DIA_BAN = {  # tỉnh/thành: [(phường/xã, quận/huyện hoặc None)], đường
    "TP. Hồ Chí Minh": ([("Phường Bến Nghé", "Quận 1"), ("Phường 7", "Quận 3"),
                         ("Phường Tân Định", "Quận 1"),
                         ("Phường 12", "Quận Bình Thạnh")],
                        ["Lê Lợi", "Nguyễn Thị Minh Khai", "Võ Văn Tần",
                         "Điện Biên Phủ", "Cách Mạng Tháng 8"]),
    "Hà Nội": ([("Phường Hàng Bạc", "Quận Hoàn Kiếm"),
                ("Phường Dịch Vọng", "Quận Cầu Giấy"),
                ("Phường Kim Liên", "Quận Đống Đa")],
               ["Trần Duy Hưng", "Xuân Thủy", "Phạm Ngọc Thạch", "Hàng Bạc"]),
    "Đà Nẵng": ([("Phường Hải Châu", None), ("Phường Thanh Khê", None)],
                ["Bạch Đằng", "Lê Duẩn", "Hùng Vương"]),
    "Cần Thơ": ([("Phường Ninh Kiều", None)], ["Hòa Bình", "Trần Phú"]),
    "Hải Phòng": ([("Phường Lê Chân", None)], ["Lạch Tray", "Tô Hiệu"]),
    "Đồng Nai": ([("Phường Trấn Biên", None)], ["Phạm Văn Thuận"]),
    "Khánh Hòa": ([("Phường Nha Trang", None)], ["Trần Phú", "Thái Nguyên"]),
}
CACH_VIET = {
    "TP. Hồ Chí Minh": ["TP.HCM", "Tp HCM", "TP. Hồ Chí Minh", "HCM",
                        "Sài Gòn", "Thành phố Hồ Chí Minh"],
    "Hà Nội": ["Hà Nội", "HN", "TP Hà Nội", "Thành phố Hà Nội", "Ha Noi"],
    "Đà Nẵng": ["Đà Nẵng", "TP Đà Nẵng", "Da Nang", "DN"],
    "Cần Thơ": ["Cần Thơ", "TP. Cần Thơ"],
    "Hải Phòng": ["Hải Phòng", "Hai Phong"],
    "Đồng Nai": ["Đồng Nai", "Tỉnh Đồng Nai", "DN"],
    "Khánh Hòa": ["Khánh Hòa", "Khánh Hoà", "Tỉnh Khánh Hòa"],
}
DAU_SO = ["032", "033", "034", "035", "036", "037", "038", "039", "070",
          "076", "077", "078", "079", "081", "082", "083", "084", "085",
          "056", "058", "059", "090", "091", "093", "094", "096", "097",
          "098", "086", "088", "089"]
CU = {moi: cu for cu, moi in qt.DOI_DAU_SO_CU.items()}


def chu_moi(ten):          # kiểu đặt dấu mới: Hòa -> Hoà
    qt.KIEU_DAU = "moi"
    kq = " ".join(dat_dau(t.lower()).capitalize() for t in ten.split())
    qt.KIEU_DAU = "cu"
    return kq


def tao_khach():
    gioi = rd.choice(["nam", "nữ"])
    if rd.random() < 0.012:
        ten, gioi = rd.choice(HO_KEP)
    else:
        ten = f"{rd.choice(HO)} {rd.choice(DEM[gioi])} {rd.choice(TEN[gioi])}"
    tinh = rd.choice(list(DIA_BAN))
    don_vi, duong = DIA_BAN[tinh]
    phuong, quan = rd.choice(don_vi)
    so_nha = str(rd.randint(1, 250)) + rd.choice(["", "", "", "A", "/4B"])
    phan = [f"{so_nha} {rd.choice(duong)}", phuong] + ([quan] if quan else [])
    sdt = rd.choice(DAU_SO) + f"{rd.randint(0, 9_999_999):07d}"
    return {"gioi": gioi, "ten": ten, "sdt": sdt, "phu": "",
            "loai": "di động", "phan": phan, "tinh": tinh}


def ten_ban(k):
    t = k["ten"]
    if t != chu_moi(t) and rd.random() < 0.5:
        t = chu_moi(t); loi["kiểu đặt dấu mới"] += 1
    r = rd.random()
    if r < 0.15:
        t = t.upper(); loi["viết hoa hết"] += 1
    elif r < 0.30:
        t = t.lower(); loi["viết thường hết"] += 1
    if rd.random() < 0.08:
        t = rd.choice(["Anh ", "A. "] if k["gioi"] == "nam"
                      else ["Chị ", "C. "]) + t
        loi["có xưng hô"] += 1
    if rd.random() < 0.2:
        w = t.split()
        i = rd.randrange(len(w))
        w[i] = w[i] + " "
        t = rd.choice(["", " "]) + " ".join(w) + rd.choice(["", "  "])
        loi["thừa dấu cách"] += 1
    if rd.random() < 0.03:
        t += rd.choice([" .", " 2"]); loi["ký tự thừa"] += 1
    if rd.random() < 0.1:
        t = ud.normalize("NFD", t); loi["Unicode tổ hợp"] += 1
    return t


def sdt_ban(k):
    s, r = k["sdt"], rd.random()
    if r < 0.12:
        loi["SĐT có dấu cách"] += 1; return f"{s[:4]} {s[4:7]} {s[7:]}"
    if r < 0.22:
        loi["SĐT có dấu chấm"] += 1; return f"{s[:4]}.{s[4:7]}.{s[7:]}"
    if r < 0.29:
        loi["SĐT dạng +84"] += 1; return f"+84 {s[1:4]} {s[4:7]} {s[7:]}"
    if r < 0.33:
        loi["SĐT dạng 84..."] += 1; return "84" + s[1:]
    if r < 0.43:
        loi["SĐT mất số 0 đầu"] += 1; return int(s)
    if r < 0.51 and s[:3] in CU:
        loi["SĐT đầu số 11 số cũ"] += 1; return CU[s[:3]] + s[3:]
    if r < 0.55:
        k["phu"] = rd.choice(DAU_SO) + f"{rd.randint(0, 9_999_999):07d}"
        loi["ô có 2 số"] += 1
        return s + rd.choice([" / ", " - "]) + k["phu"]
    if r < 0.58:
        k["sdt"] = s = "028" + f"{rd.randint(0, 99_999_999):08d}"
        k["loai"] = "cố định"; loi["số cố định"] += 1
        return f"({s[:3]}) {s[3:7]} {s[7:]}"
    if r < 0.60:
        k["sdt"], k["loai"] = "", "không hợp lệ"; loi["SĐT thiếu số"] += 1
        return s[:-1]
    if r < 0.62:
        k["sdt"], k["loai"] = "", "trống"; loi["thiếu SĐT"] += 1
        return None
    return s


def dia_chi_ban(k):
    phan = list(k["phan"])
    cach = {"Phường": ["P.", "P. ", "phường ", "Phường "],
            "Quận": ["Q.", "Q", "quận ", "Quận "]}
    for i, p in enumerate(phan):
        dau, _, ten = p.partition(" ")
        if dau in cach and rd.random() < 0.6:
            viet = rd.choice(cach[dau])
            ok = viet.endswith((" ", ".")) or ten.isdigit()
            if ok and viet + ten != p:
                phan[i] = viet + ten; loi["P., Q. viết kiểu khác"] += 1
    tinh = rd.choice(CACH_VIET[k["tinh"]])
    if rd.random() < 0.03:
        loi["thiếu tỉnh, thành"] += 1
    else:
        phan.append(tinh)
        if tinh != k["tinh"]:
            loi["tên tỉnh viết khác"] += 1
    noi = rd.choice([", "] * 6 + [",", " , ", ",, "])
    if noi != ", ":
        loi["dấu phẩy lộn xộn"] += 1
    s = noi.join(phan)
    if rd.random() < 0.12:
        s = s.lower(); loi["địa chỉ viết thường"] += 1
    return s


khach = [tao_khach() for _ in range(170)]
dong = [(k, False) for k in khach]
for _ in range(10):                       # 10 khách được nhập lại lần nữa
    goc = dict(rd.choice(khach[:150]))
    dong.insert(rd.randint(60, len(dong)), (goc, True))

wb = Workbook()
ws = wb.active
ws.title = "Khách hàng"
ws.append(["STT", qt.COT["ten"], qt.COT["sdt"], qt.COT["dia_chi"]])
dap_an, so_thuong = [], []
for stt, (k, lap) in enumerate(dong, 1):
    k = dict(k)
    sdt_tho = sdt_ban(k)
    if sdt_tho == k["sdt"]:
        so_thuong.append(stt)
    ws.append([stt, ten_ban(k), sdt_tho, dia_chi_ban(k)])
    phan = k["phan"] + [k["tinh"]]
    dap_an.append([stt, k["ten"], k["sdt"], k["phu"], k["loai"],
                   ", ".join(phan), k["tinh"]])
loi["khách nhập 2 lần"] = 10

# Một số máy bàn cũ ở TP.HCM: 08 3xxx xxxx (trước năm 2017)
cu = rd.choice(so_thuong)
ws.cell(cu + 1, 3, "08 3829 1234")
dap_an[cu - 1][2:5] = ["02838291234", "", "cố định"]
loi["máy bàn mã vùng cũ"] += 1
wb.save("du_lieu/khach_hang_tong_hop.xlsx")
with open("du_lieu/dap_an.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["STT", "Họ và tên", "SĐT", "SĐT phụ", "Loại số", "Địa chỉ",
                "Tỉnh/Thành"])
    w.writerows(dap_an)

# File của chi nhánh khác: đặt tên cột kiểu khác
wb2 = Workbook()
wb2.active.append(["STT", "Tên khách", "SĐT", "Địa chỉ giao hàng"])
wb2.active.append([1, "Ngô Thị Lan", "0912 000 111", "5 Lê Duẩn, Đà Nẵng"])
wb2.save("du_lieu/khach_hang_chi_nhanh_2.xlsx")

print(f"Đã tạo du_lieu/khach_hang_tong_hop.xlsx: {len(dong)} dòng, seed 606")
print("Lỗi nhập liệu cài sẵn (một dòng có thể dính nhiều lỗi):")
muc = sorted(loi.items(), key=lambda x: -x[1])
for (a, b), (c, d) in zip(muc[::2], muc[1::2] + [("", "")]):
    print(f"  {a:<24}{b:>4}     {c:<24}{d:>4}")
print("Đáp án để tự kiểm tra: du_lieu/dap_an.csv")
