"""Tạo file theo dõi hợp đồng lao động GIẢ LẬP của một công ty giả định.

80 nhân viên, mỗi người 1–3 hợp đồng (cả lịch sử ký). Tên người là tên
giả, seed cố định 1203, nên chạy lại luôn ra đúng các con số. Cố tình cài
sẵn những lỗi hay gặp trong file theo dõi hợp đồng thật.
"""
import calendar
import csv
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

rd = random.Random(1203)
CHOT = date(2026, 12, 1)
XD, KXD = "Xác định thời hạn", "Không xác định thời hạn"
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
      "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
NAM = (["Văn", "Minh", "Quang", "Đức", "Hữu", "Gia"],
       ["Bảo", "Dũng", "Hải", "Hiếu", "Khoa", "Lâm", "Nghĩa", "Phong",
        "Tài", "Thịnh", "Toàn", "Trí", "Vinh", "Kiên"])
NU = (["Thị", "Ngọc", "Thu", "Thanh", "Mỹ", "Kim"],
      ["Anh", "Châu", "Diễm", "Giang", "Hạnh", "Linh", "My", "Nhung",
       "Oanh", "Phương", "Tâm", "Trinh", "Vân", "Yến"])
PHONG = (["Kinh doanh"] * 20 + ["Kho vận"] * 18 + ["Kỹ thuật"] * 14
         + ["Chăm sóc khách hàng"] * 12 + ["Kế toán"] * 8
         + ["Hành chính – Nhân sự"] * 8)
# Mỗi nhân viên một "tình huống"; phần còn lại là HĐ không xác định thời hạn
TINH_HUONG = (["qua_han_lau"] * 1 + ["qua_han"] * 2 + ["duoi_30"] * 7
              + ["tu_31_60"] * 9 + ["da_ky_moi"] * 2 + ["da_nghi"] * 3
              + ["thieu_ngay"] * 2 + ["nguoc_ngay"] * 1 + ["xd_xa"] * 18)
TINH_HUONG += ["kxd"] * (80 - len(TINH_HUONG))


def cong_thang(d, n):            # cộng (hoặc trừ) n tháng
    y, m = divmod(d.month - 1 + n, 12)
    nam, thang = d.year + y, m + 1
    return date(nam, thang, min(d.day, calendar.monthrange(nam, thang)[1]))


hd = []                          # các dòng hợp đồng


def ky(ma, loai, bat_dau, thang=None):
    ket_thuc = cong_thang(bat_dau, thang) - timedelta(1) if thang else None
    hd.append({"ma": ma, "loai": loai, "bat_dau": bat_dau,
               "ket_thuc": ket_thuc})


def chuoi_xd(ma, het_han, lan):  # HĐ xác định thời hạn cuối hết hạn het_han
    thang = rd.choice([12, 12, 24, 36])
    bd = cong_thang(het_han + timedelta(1), -thang)
    if lan == 2:
        t0 = rd.choice([12, 24])
        ky(ma, XD, cong_thang(bd, -t0), t0)
    ky(ma, XD, bd, thang)


ten_da_co, nv = set(), {}
rd.shuffle(PHONG)
rd.shuffle(TINH_HUONG)
for i in range(80):
    ma = f"NV{i + 1:03d}"
    while True:
        dem, ten = NAM if rd.random() < 0.5 else NU
        ho_ten = f"{rd.choice(HO)} {rd.choice(dem)} {rd.choice(ten)}"
        if ho_ten not in ten_da_co:
            break
    ten_da_co.add(ho_ten)
    th, lan = TINH_HUONG[i], rd.choice([1, 1, 2])
    nv[ma] = {"ten": ho_ten, "phong": PHONG[i], "th": th,
              "tt": "Đã nghỉ việc" if th == "da_nghi" else "Đang làm việc"}
    if th == "qua_han_lau":
        chuoi_xd(ma, CHOT - timedelta(rd.randint(35, 45)), lan)
    elif th == "qua_han":
        chuoi_xd(ma, CHOT - timedelta(rd.randint(3, 25)), lan)
    elif th == "duoi_30":
        chuoi_xd(ma, CHOT + timedelta(rd.randint(0, 30)), lan)
    elif th in ("tu_31_60", "da_nghi"):
        chuoi_xd(ma, CHOT + timedelta(rd.randint(31, 60)), lan)
    elif th == "da_ky_moi":      # đã ký HĐ mới, bắt đầu sau ngày chốt
        chuoi_xd(ma, CHOT + timedelta(rd.randint(10, 25)), 1)
        ky(ma, XD, hd[-1]["ket_thuc"] + timedelta(1), 24)
    elif th in ("thieu_ngay", "nguoc_ngay"):
        chuoi_xd(ma, CHOT + timedelta(rd.randint(70, 200)), 1)
        kt = hd[-1]["ket_thuc"]
        hd[-1]["ket_thuc"] = (None if th == "thieu_ngay"   # quên nhập
                              else kt.replace(year=kt.year - 2, day=1))
    elif th == "xd_xa":
        bd = CHOT - timedelta(rd.randint(10, 280))
        if lan == 2:
            ky(ma, XD, cong_thang(bd, -12), 12)
        ky(ma, XD, bd, rd.choice([12, 24, 36]))
    else:                        # HĐ không xác định thời hạn, trước đó 1–2 HĐ
        bd = CHOT - timedelta(rd.randint(60, 1500))
        chuoi_xd(ma, bd - timedelta(1), lan)
        ky(ma, KXD, bd)

# File theo dõi thật thường xếp theo ngày ký, lịch sử nằm xen kẽ nhau
hd.sort(key=lambda r: (r["bat_dau"], r["ma"]))
dem_nam = Counter()
for r in hd:
    dem_nam[r["bat_dau"].year] += 1
    r["so_hd"] = f"{dem_nam[r['bat_dau'].year]:03d}/{r['bat_dau'].year}/HĐLĐ"
    if rd.random() < 0.2:        # mỗi người nhập một kiểu
        r["loai_ghi"] = rd.choice(["XĐTH", "HĐ xác định thời hạn"] if
                                  r["loai"] == XD else
                                  ["KXĐTH", "HĐ không xác định thời hạn"])
    else:
        r["loai_ghi"] = r["loai"]

# Ô ngày: phần lớn là ngày thật, 6 ô gõ dạng chữ, 3 ô bị đổi thành số seri
o_ngay = [(i, c) for i, r in enumerate(hd) for c in ("bat_dau", "ket_thuc")
          if r[c] is not None]
chon = rd.sample(o_ngay, 9)
kieu = {o: "chữ" for o in chon[:6]} | {o: "số" for o in chon[6:]}

wb = Workbook()
ws = wb.active
ws.title = "Hợp đồng"
ws.append(["Mã NV", "Họ tên", "Phòng ban", "Số HĐ", "Loại HĐ",
           "Ngày bắt đầu", "Ngày kết thúc", "Trạng thái"])
xem = []
for i, r in enumerate(hd):
    n = nv[r["ma"]]
    dong = [r["ma"], n["ten"], n["phong"], r["so_hd"], r["loai_ghi"]]
    for c in ("bat_dau", "ket_thuc"):
        d = r[c]
        if kieu.get((i, c)) == "chữ":
            d = d.strftime("%d/%m/%Y")
        elif kieu.get((i, c)) == "số":
            d = (d - date(1899, 12, 30)).days
        dong.append(d)
    ws.append(dong + [n["tt"]])
    for o in ws[ws.max_row][5:7]:
        if isinstance(o.value, date):
            o.number_format = "DD/MM/YYYY"
    if i < 6:
        xem.append([v.strftime("%d/%m/%Y") if isinstance(v, date) else
                    ("" if v is None else v) for v in dong + [n["tt"]]])
Path("du_lieu").mkdir(exist_ok=True)
wb.save("du_lieu/danh_sach_hop_dong.xlsx")
with open("mau_file_goc.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([[c.value for c in ws[1]]] + xem)

th = Counter(v["th"] for v in nv.values())
print("Đã tạo du_lieu/danh_sach_hop_dong.xlsx (dữ liệu giả lập, seed 1203)")
print(f"{len(nv)} nhân viên, {len(hd)} dòng hợp đồng "
      f"(gồm cả hợp đồng cũ đã hết hạn)")
print(f"Cách ghi Loại HĐ: {len({r['loai_ghi'] for r in hd})} kiểu khác nhau")
print("Các tình huống cài sẵn (tính tại ngày 01/12/2026):")
print(f"  HĐ đã hết hạn, chưa có HĐ mới : {th['qua_han'] + th['qua_han_lau']}"
      f" người ({th['qua_han_lau']} người đã quá 30 ngày)")
print(f"  Hết hạn trong 30 ngày tới     : {th['duoi_30']} người")
print(f"  Hết hạn sau 31 đến 60 ngày    : {th['tu_31_60']} người")
print(f"  Đã ký sẵn HĐ mới, chưa tới ngày: {th['da_ky_moi']} người")
print(f"  Đã nghỉ việc, HĐ cũ sắp hết   : {th['da_nghi']} người")
print(f"  Quên nhập ngày kết thúc       : {th['thieu_ngay']} dòng")
print(f"  Gõ nhầm năm kết thúc          : {th['nguoc_ngay']} dòng")
print("  Ô ngày gõ dạng chữ: 6 ô · ô ngày bị đổi thành số: 3 ô")
