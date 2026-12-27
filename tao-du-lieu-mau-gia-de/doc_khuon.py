"""Đọc file thật NGAY TRÊN MÁY MÌNH, chỉ ghi lại "khuôn" ra khuon.json.

Khuôn = tên cột, kiểu dữ liệu, tỉ lệ ô trống, mẫu ký tự, khoảng giá trị.
Cột nhạy cảm KHÔNG bao giờ được chép giá trị, chỉ chép mẫu và độ dài.
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime

import pandas as pd

NHAY_CAM = {"Họ tên", "CCCD", "Điện thoại", "Số tài khoản", "Ghi chú"}
TOI_DA_DANH_MUC = 8        # cột có không quá 8 giá trị khác nhau: danh mục
LAM_TRON = 1_000_000       # min, max của cột số làm tròn ra triệu đồng

FILE = sys.argv[1] if len(sys.argv) > 1 else "du_lieu_that/nhan_su_T11_2026.xlsx"
df = pd.read_excel(FILE, dtype=object)       # giữ nguyên ô chữ, ô số


def so_dang_chu(v):                          # "9.200.000" gõ thành chữ
    return isinstance(v, str) and re.fullmatch(r"\d{1,3}(\.\d{3})+", v)


def mau(v):                    # NV1234 -> NV9999, số 0 đầu giữ nguyên
    v = re.sub(r"[1-9]", "9", str(v))
    return v[0] + v[1:].replace("0", "9")


khuon = []
for ten in df.columns:
    s = df[ten].dropna()
    c = {"ten": ten, "trong": round(1 - len(s) / len(df), 3)}
    if all(isinstance(v, datetime) for v in s):
        c |= {"kieu": "ngày", "tu_nam": min(s).year, "den_nam": max(s).year}
    elif ten not in NHAY_CAM and s.nunique() <= TOI_DA_DANH_MUC:
        dem = Counter(int(v) if isinstance(v, float) else v for v in s)
        c |= {"kieu": "danh mục", "gia_tri": dem.most_common()}  # cặp
    elif all(isinstance(v, (int, float)) or so_dang_chu(v) for v in s):
        so = [int(str(v).replace(".", "")) for v in s]
        c |= {"kieu": "số", "buoc": 100_000 if all(x % 100_000 == 0
                                                     for x in so) else 1,
              "min": min(so) // LAM_TRON * LAM_TRON,
              "max": -(-max(so) // LAM_TRON) * LAM_TRON,
              "o_dang_chu": sum(isinstance(v, str) for v in s)}
    elif "tên" in ten.lower():
        c |= {"kieu": "họ tên", "so_chu": sorted({len(v.split()) for v in s})}
    elif all(re.fullmatch(r"[A-Z0-9]+", str(v)) for v in s):
        dem = Counter(mau(v) for v in s)
        c |= {"kieu": "mã", "mau": {k: round(n / len(s), 3)
                                    for k, n in dem.most_common()},
              "khong_trung": bool(s.is_unique)}
    else:
        c |= {"kieu": "chữ tự do", "do_dai": [min(map(len, s)),
                                               max(map(len, s))]}
    c["nhay_cam"] = ten in NHAY_CAM
    khuon.append(c)

json.dump({"so_dong": len(df), "cot": khuon},
          open("khuon.json", "w", encoding="utf-8"), ensure_ascii=False,
          indent=1)
print(f"Đọc {FILE}: {len(df)} dòng x {len(df.columns)} cột (trên máy mình)")
print(f"{'Cột':<17}{'Kiểu':<11}{'Trống':>6}  Khuôn ghi lại")
for c in khuon:
    if c["kieu"] == "danh mục":
        ghi = f"{len(c['gia_tri'])} giá trị"
    elif c["kieu"] == "số":
        ghi = (f"{c['min'] // 10**6}–{c['max'] // 10**6} triệu, "
               f"{c['o_dang_chu']} ô dạng chữ")
    elif c["kieu"] == "mã":
        ghi = " | ".join(list(c["mau"])[:2]) + (" ..." if len(c["mau"]) > 2
                                                else "")
    elif c["kieu"] == "ngày":
        ghi = f"năm {c['tu_nam']}–{c['den_nam']}"
    elif c["kieu"] == "họ tên":
        ghi = f"{'–'.join(map(str, c['so_chu']))} chữ"
    else:
        ghi = f"dài {c['do_dai'][0]}–{c['do_dai'][1]} ký tự"
    dau = "*" if c["nhay_cam"] else " "
    print(f"{dau}{c['ten']:<16}{c['kieu']:<11}{c['trong']:>6.0%}  {ghi}")
print("(*) cột nhạy cảm: không chép giá trị nào, chỉ chép mẫu, độ dài")
print("Đã ghi khuon.json")
