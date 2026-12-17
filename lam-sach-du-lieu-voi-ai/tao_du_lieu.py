"""Tạo dữ liệu giả lập: danh sách khách hàng đăng ký nhận hóa đơn điện tử,
do 4 nhân viên kinh doanh nhập tay rồi gộp lại. Seed cố định = chạy lại ra y hệt.
Ghi: khach_hang_tho.csv và dap_an_loi.json (số lỗi đã cài, để đối chiếu)."""
import json
import random
import unicodedata

import pandas as pd

from quy_tac import COT

rd = random.Random(68)
LOI = {}

LOI_HINH = ["TNHH", "Cổ phần"]
TEN = ["An Phát", "Minh Long", "Hải Đăng", "Sao Mai", "Phú Thịnh", "Tân Việt",
       "Bảo Ngọc", "Hưng Thịnh", "Đại Dương", "Kim Cương", "Thành Công",
       "Việt Hưng", "Hoàng Gia", "Nam Phong", "Trường Sơn", "Bình Minh",
       "Gia Khang", "Phương Đông", "Thiên Phúc", "Lộc Phát", "Hòa Bình",
       "Mai Linh", "Quang Huy", "Đức Tín", "Hồng Hà", "Sông Hàn", "Ngọc Lan",
       "Thái Sơn", "Vạn Xuân", "Tiến Đạt", "Cát Tường", "Hà Thanh",
       "Phúc An", "Kiến Trúc Xanh", "Nhật Minh", "Thủy Tiên", "Long Hải",
       "Đông Á", "Tâm Đức", "Hải Âu"]
NGANH = ["Thương mại", "Xây dựng", "Vận tải", "In ấn", "Thực phẩm", "Nội thất",
         "Thiết bị điện", "Dịch vụ", "Bao bì", "Du lịch", "Cơ khí", "Dược phẩm"]
TINH = {"01": "Hà Nội", "03": "TP. Hồ Chí Minh", "02": "Hải Phòng",
        "04": "Đà Nẵng", "18": "Cần Thơ"}
KHAC = {"Hà Nội": ["HN", "Ha Noi", "hà nội"],
        "TP. Hồ Chí Minh": ["TP HCM", "HCM", "Sài Gòn", "TP.HCM", "Hồ Chí Minh"],
        "Hải Phòng": ["HP", "Hai Phong"], "Đà Nẵng": ["Da Nang", "đà nẵng"],
        "Cần Thơ": ["Can Tho", "cần thơ"]}
NGUOI = ["Lan", "Hùng", "Thảo", "Quân"]


def khong_dau(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def dem(ten, n=1):
    LOI[ten] = LOI.get(ten, 0) + n


# 1) 480 khách hàng sạch, tên và MST không trùng
combo = [(lh, t, ng) for lh in LOI_HINH for t in TEN for ng in NGANH]
rd.shuffle(combo)
mst_da_co, dong = set(), []
for lh, t, ng in combo[:480]:
    ma = rd.choice(list(TINH))
    while (mst := ma + "0" + "".join(rd.choices("0123456789", k=7))) in mst_da_co:
        pass
    mst_da_co.add(mst)
    if rd.random() < 0.08:
        mst += f"-00{rd.randint(1, 3)}"
    mien = khong_dau(t + ng).lower().replace(" ", "")
    email = f"{rd.choice(['ketoan', 'hoadon', 'kt'])}@{mien}.vn"
    dong.append({"Người nhập": rd.choice(NGUOI), "Tên đơn vị": f"Công ty {lh} {ng} {t}",
                 "MST": mst, "Email nhận HĐ": email, "Tỉnh/TP": TINH[ma[:2]]})

# 2) Lỗi "trình bày" (sửa được theo quy tắc), cho phép chồng lên nhau
idx = list(range(len(dong)))
for i in rd.sample(idx, 90):
    d = dong[i]
    viet_tat = rd.choice(["Cty", "CTY", "cty", "Công Ty"])
    d["Tên đơn vị"] = d["Tên đơn vị"].replace("Công ty", viet_tat, 1)
    if "Cổ phần" in d["Tên đơn vị"] and rd.random() < 0.6:
        d["Tên đơn vị"] = d["Tên đơn vị"].replace("Cổ phần", "CP", 1)
    dem("Tên viết tắt Cty/CP (ô)")
for i in rd.sample(idx, 60):
    d = dong[i]
    d["Tên đơn vị"] = "  " + d["Tên đơn vị"].replace(" ", "  ", 1) + " "
    dem("Thừa khoảng trắng (ô)")
tron = [i for i in idx if "-" not in dong[i]["MST"]]
for i in rd.sample(tron, 55):
    m = dong[i]["MST"]
    dong[i]["MST"] = (f"{m[:4]} {m[4:7]} {m[7:]}" if rd.random() < 0.7
                      else f"{m[:4]}.{m[4:7]}.{m[7:]}")
    dem("MST có dấu cách, dấu chấm (ô)")
cn = [i for i in idx if "-" in dong[i]["MST"]]
for i in rd.sample(cn, 10):
    dong[i]["MST"] = dong[i]["MST"].replace("-", "")
    dem("MST chi nhánh thiếu gạch (ô)")
for i in rd.sample(idx, 70):
    e = dong[i]["Email nhận HĐ"]
    dong[i]["Email nhận HĐ"] = rd.choice([e.upper(), e.capitalize(), " " + e])
    dem("Email viết hoa, thừa dấu cách (ô)")
for i in idx:
    if rd.random() < 0.45:
        dong[i]["Tỉnh/TP"] = rd.choice(KHAC[dong[i]["Tỉnh/TP"]])
        dem("Tỉnh/TP viết kiểu khác (ô)")

# 3) Lỗi phải đưa vào Cần xem: mỗi dòng chỉ một lỗi, không chồng nhau
xau = rd.sample(idx, 30)
for i in xau[:6]:
    m = dong[i]["MST"].replace(" ", "").replace(".", "")
    dong[i]["MST"] = m[:5] + m[6:]
    dem("MST thiếu 1 số (dòng)")
for i in xau[6:9]:
    m = dong[i]["MST"].replace(" ", "").replace(".", "")[:10]
    dong[i]["MST"] = m + rd.choice("0123456789")
    dem("MST thừa 1 số (dòng)")
for i in xau[9:17]:
    e = dong[i]["Email nhận HĐ"].strip().lower()
    dong[i]["Email nhận HĐ"] = e[::-1].replace(".", ",", 1)[::-1]
    dem("Email dấu phẩy thay dấu chấm (dòng)")
for i in xau[17:21]:
    dong[i]["Email nhận HĐ"] = dong[i]["Email nhận HĐ"].replace("@", "")
    dem("Email thiếu @ (dòng)")
for i in xau[21:26]:
    dong[i]["Tỉnh/TP"] = ""
    dem("Tỉnh/TP bỏ trống (dòng)")
for i in xau[26:]:
    dong[i]["Tỉnh/TP"] = "ĐN"
    dem("Tỉnh/TP ghi tắt 'ĐN' (dòng)")

# 4) Trùng: hai người cùng nhập một khách hàng
tot = [i for i in idx if i not in xau]
nguon = rd.sample(tot, 33)
them = []
for k, i in enumerate(nguon[:24]):
    b = dict(dong[i])
    b["Người nhập"] = rd.choice([n for n in NGUOI if n != b["Người nhập"]])
    if k < 15:  # chỉ khác cách viết: trùng sau khi làm sạch
        b["Email nhận HĐ"] = b["Email nhận HĐ"].strip().upper()
        b["Tên đơn vị"] = b["Tên đơn vị"].strip() + "  "
        dem("Trùng sau khi làm sạch (dòng)")
    else:
        dem("Trùng y hệt (dòng)")
    them.append(b)
for i in nguon[24:]:
    b = dict(dong[i])
    b["Người nhập"] = rd.choice([n for n in NGUOI if n != b["Người nhập"]])
    b["Email nhận HĐ"] = "hoadon.moi@" + b["Email nhận HĐ"].strip().lower().split("@")[1]
    them.append(b)
    dem("Cùng MST, khác email (dòng)")

dong += them
rd.shuffle(dong)
df = pd.DataFrame(dong)
df.insert(0, "Dòng", [str(i) for i in range(2, len(df) + 2)])  # như số dòng Excel
df = df[COT]
df.to_csv("khach_hang_tho.csv", index=False, encoding="utf-8")
json.dump(LOI, open("dap_an_loi.json", "w", encoding="utf-8"), ensure_ascii=False)

print(f"Đã tạo khach_hang_tho.csv: {len(df)} dòng, {len(NGUOI)} người nhập, "
      f"{df.shape[1]} cột")
print("Lỗi cài sẵn (dữ liệu giả lập, seed 68):")
for k, v in LOI.items():
    print(f"  {k:<40}{v:>5}")
