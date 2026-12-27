"""Soạn sẵn đoạn yêu cầu gửi AI: mô tả khuôn + 5 dòng GIẢ + việc cần làm.

Trước khi ghi ra file, quét lại toàn bộ đoạn chữ: nếu có bất kỳ giá trị
nhạy cảm nào của file thật thì dừng, không ghi.
"""
import json
import sys

import pandas as pd

khuon = json.load(open("khuon.json", encoding="utf-8"))
gia = pd.read_excel("du_lieu_gia/nhan_su_GIA.xlsx", dtype=str).head(5)

phan = ["Mình có một file Excel, sheet đầu tiên, các cột như sau:"]
for c in khuon["cot"]:
    mo_ta = c["kieu"]
    if c["kieu"] == "danh mục":
        mo_ta += ": " + ", ".join(str(v) for v, _ in c["gia_tri"])
    elif c["kieu"] == "mã":
        mo_ta += " dạng " + " hoặc ".join(c["mau"]) + (
            ", không trùng" if c["khong_trung"] else "")
    elif c["kieu"] == "số":
        mo_ta += f" nguyên, đồng, {c['min']:,} đến {c['max']:,}".replace(
            ",", ".")
    elif c["kieu"] == "ngày":
        mo_ta += " dd/mm/yyyy"
    elif c["kieu"] == "họ tên":
        mo_ta += " tiếng Việt có dấu"
    if c.get("o_dang_chu"):
        mo_ta += "; có ô gõ thành chữ như 9.200.000"
    if c["trong"]:
        mo_ta += f"; khoảng {c['trong']:.0%} ô trống"
    phan.append(f"- {c['ten']}: {mo_ta}")
phan += ["", "5 dòng dữ liệu GIẢ, cùng khuôn với file thật:",
         gia.fillna("").to_csv(index=False).strip(), "",
         "Hãy viết script Python dùng pandas: tổng (Lương cơ bản + Phụ cấp)",
         "theo Phòng ban, và đếm HĐ hết hạn trong 60 ngày kể từ 01/12/2026."]
yeu_cau = "\n".join(phan)

that = pd.read_excel("du_lieu_that/nhan_su_T11_2026.xlsx", dtype=str)
nhay_cam = [v for c in ("Họ tên", "CCCD", "Điện thoại", "Số tài khoản",
                        "Ghi chú") for v in that[c].dropna()]
lot = [v for v in nhay_cam if v in yeu_cau]
print(f"Đoạn yêu cầu: {len(yeu_cau.splitlines())} dòng, {len(yeu_cau)} ký tự")
print(f"Quét {len(nhay_cam)} giá trị nhạy cảm của file thật: "
      f"{len(lot)} lọt vào")
if lot:
    sys.exit("DỪNG: đoạn yêu cầu chứa dữ liệu thật, không ghi file.")
open("yeu_cau_gui_ai.txt", "w", encoding="utf-8").write(yeu_cau)
print("Đã ghi yeu_cau_gui_ai.txt. Mười dòng đầu:")
for d in yeu_cau.splitlines()[:10]:
    print("  " + (d if len(d) <= 76 else d[:73] + "..."))
