"""Đọc bảng giá vốn, tính giá bán tối thiểu cho từng sàn, so với giá đang bán
và ghi ra file Excel. Cách chạy: python tinh_gia.py [đường dẫn file .xlsx]"""
import re
import sys
from decimal import Decimal as D

import pandas as pd

from cong_thuc import (boc_tach, gia_ban_toi_thieu, phi_co_dinh, pt, so,
                       ty_le_phi)
from phi_san import BIEN_MAC_DINH, SAN
from xuat_excel import ghi_excel

FILE = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/san_pham.xlsx"
CAN_CO = ["Mã SP", "Tên sản phẩm", "Giá vốn", "Biên mong muốn", "Giá đang bán"]


def doc_gia_von(o):
    """Nhận số, hoặc chữ đúng kiểu 152.000; còn lại trả None để xem lại."""
    chu = o.strip() if isinstance(o, str) else ""
    if re.fullmatch(r"\d{1,3}(\.\d{3})+|\d+", chu):
        return int(chu.replace(".", ""))
    if isinstance(o, (int, float)) and o == o and o > 0 and o == int(o):
        return int(o)
    return None


df = pd.read_excel(FILE, dtype=object)
thieu = [c for c in CAN_CO if c not in df.columns]
if thieu:
    sys.exit(f"LỖI: thiếu cột {thieu}. Các cột đang có: {list(df.columns)}")

bien = pd.to_numeric(df["Biên mong muốn"], errors="coerce")
nham = df[bien > 1]
if len(nham):
    print(f"LỖI: {len(nham)} dòng có biên mong muốn lớn hơn 100%:")
    for _, r in nham.head(3).iterrows():
        print(f"  {r['Mã SP']}: ô ghi {r['Biên mong muốn']} "
              f"(= {pt(D(str(r['Biên mong muốn'])), 0)})")
    print("Có thể ô được gõ 25 thay vì 25%. Hãy sửa ô thành 25% hoặc 0,25.")
    sys.exit(1)

print(f"Đọc {FILE}: {len(df)} sản phẩm · biên mặc định {pt(BIEN_MAC_DINH, 0)}")
for san in SAN:
    print(f"  {san}: phí {pt(ty_le_phi(san))} giá bán + "
          f"{so(phi_co_dinh(san))} đ/đơn")

ket_qua, boc, can_xem, doc_chu = [], [], [], []
for (_, r), b in zip(df.iterrows(), bien):
    von = doc_gia_von(r["Giá vốn"])
    muc = BIEN_MAC_DINH if pd.isna(b) else D(str(b))
    dong = {"Mã SP": r["Mã SP"], "Tên sản phẩm": r["Tên sản phẩm"],
            "Giá vốn": von, "Biên mong muốn": float(muc)}
    if von is None:
        ly_do = ("Giá vốn bỏ trống" if pd.isna(r["Giá vốn"]) else
                 f"Giá vốn không đọc được: {r['Giá vốn']!r}")
        can_xem.append([r["Mã SP"], r["Tên sản phẩm"], ly_do])
        continue
    if isinstance(r["Giá vốn"], str):
        doc_chu.append(f"{r['Mã SP']} '{r['Giá vốn']}' -> số {so(von)}")
    try:
        for san in SAN:
            gia, tran = gia_ban_toi_thieu(von, muc, san)
            dong[f"Giá {san}"] = gia
            dong[f"Chạm trần {san}"] = ", ".join(tran)
    except ValueError as e:
        can_xem.append([r["Mã SP"], r["Tên sản phẩm"], f"{san}: {e}"])
        continue
    hien_tai = int(r["Giá đang bán"])
    chi_tiet, loi, b_ht = boc_tach(hien_tai, von, "Sàn A")
    dong.update({"Giá đang bán (Sàn A)": hien_tai, "Lãi hiện tại": int(loi),
                 "Biên hiện tại": float(b_ht)})
    ket_qua.append(dong)
    chi_tiet_de_xuat, loi_dx, b_dx = boc_tach(dong["Giá Sàn A"], von, "Sàn A")
    boc.append({"Mã SP": r["Mã SP"], "Giá bán": dong["Giá Sàn A"],
                **{k: int(v) for k, v in chi_tiet_de_xuat.items()},
                "Lãi": int(loi_dx), "Biên": float(b_dx)})

kq = pd.DataFrame(ket_qua)
thap = kq[kq["Giá đang bán (Sàn A)"] < kq["Giá Sàn A"]]
lo = kq[kq["Lãi hiện tại"] < 0]
print(f"Tính được {len(kq)} sản phẩm, cần xem lại {len(can_xem)}:")
for ma, _, ly_do in can_xem:
    print(f"  {ma}: {ly_do}")
for x in doc_chu:
    print(f"Giá vốn lưu dạng chữ, đã đọc: {x}")
tran = kq[kq["Chạm trần Sàn A"] != ""]
for _, r in tran.iterrows():
    print(f"Chạm trần phí ở Sàn A: {r['Mã SP']} {r['Tên sản phẩm']}")
print(f"Giá đang bán thấp hơn giá đề xuất Sàn A: {len(thap)}/{len(kq)} SP")
print(f"  trong đó đang LỖ sau phí: {len(lo)} SP")

ghi_excel("gia_ban_de_xuat.xlsx", kq, pd.DataFrame(boc),
          pd.DataFrame(can_xem, columns=["Mã SP", "Tên sản phẩm", "Lý do"]))
print("Đã ghi gia_ban_de_xuat.xlsx (4 sheet)")
