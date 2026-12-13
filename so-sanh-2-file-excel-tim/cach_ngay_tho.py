"""Ba cách so cùng 2 file bảng giá, để thấy vì sao cần cột khóa và chuẩn hóa.

1. Đặt 2 bảng cạnh nhau, so dòng thứ n với dòng thứ n (như kéo công thức).
2. Ghép theo mã hàng nhưng so nguyên giá trị thô trong ô.
3. Script so_sanh.py: ghép theo mã hàng SAU KHI chuẩn hóa.
"""
import unicodedata

import pandas as pd

from so_sanh import KHOA, SO_SANH, doc, so_sanh

F_CU, F_MOI = "du_lieu/bang_gia_T11.xlsx", "du_lieu/bang_gia_T12.xlsx"
cu = pd.read_excel(F_CU, dtype=object)[[KHOA] + SO_SANH]
moi = pd.read_excel(F_MOI, dtype=object)[[KHOA] + SO_SANH]  # cột theo tên

# 1) So theo vị trí dòng
n = min(len(cu), len(moi))
khac = (cu.head(n).astype(str).values != moi.head(n).astype(str).values)
c1 = ["-", "-", int(khac.any(axis=1).sum())]

# 2) Theo mã hàng, giá trị thô
g = cu.merge(moi, on=KHOA, how="outer", suffixes=(" cũ", " mới"),
             indicator=True)
chung = g[g["_merge"] == "both"]
sua = pd.concat([chung[f"{c} cũ"] != chung[f"{c} mới"] for c in SO_SANH],
                axis=1).any(axis=1)
c2 = [int((g["_merge"] == "right_only").sum()),
      int((g["_merge"] == "left_only").sum()), int(sua.sum())]

# 3) Script: chuẩn hóa rồi mới so
them, xoa, bi_sua = so_sanh(doc(F_CU), doc(F_MOI))
c3 = [len(them), len(xoa), bi_sua[KHOA].nunique()]

bang = pd.DataFrame([["1. Cạnh nhau, từng dòng"] + c1,
                     ["2. Theo mã, giá trị thô"] + c2,
                     ["3. Theo mã, đã chuẩn hóa"] + c3],
                    columns=["Cách so", "Thêm mới", "Bị xóa", "Bị sửa (mã)"])
bang.to_csv("bang_cach_so.csv", index=False)
print(f"Cùng 2 file: {len(cu)} mã (cũ) và {len(moi)} mã (mới)")
print(f"{'Cách so':<28}{'Thêm':>6}{'Xóa':>6}{'Sửa':>6}")
for _, r in bang.iterrows():
    print(f"{r['Cách so']:<28}{r['Thêm mới']:>6}{r['Bị xóa']:>6}"
          f"{r['Bị sửa (mã)']:>6}")

# Vì sao cách 2 báo sai: vài ô "trông giống hệt" mà máy coi là khác
print("Ô trông giống nhau nhưng khác nhau với máy:")
gia = chung[chung["Đơn giá mới"].map(lambda x: isinstance(x, str))].iloc[0]
print(f"  {gia[KHOA]} Đơn giá: cũ {gia['Đơn giá cũ']!r} (số), "
      f"mới {gia['Đơn giá mới']!r} (chữ)")
ten = chung[chung["Tên hàng mới"].map(
    lambda x: x != unicodedata.normalize("NFC", x))].iloc[0]
print(f"  {ten[KHOA]} '{ten['Tên hàng cũ']}': {len(ten['Tên hàng cũ'])} ký tự,"
      f" bản mới {len(ten['Tên hàng mới'])} ký tự (Unicode tổ hợp)")
ma = moi[moi[KHOA].str.startswith(" ")].iloc[0][KHOA]
print(f"  Mã {ma!r} ở bản mới, {ma.strip().upper()!r} ở bản cũ")

# Bẫy khi đổi chữ sang số: dấu chấm bị hiểu là dấu thập phân
mac_dinh = pd.read_excel(F_MOI).set_index(KHOA)["Đơn giá"]
print(f"Bẫy read_excel mặc định: ô chữ {gia['Đơn giá mới']!r} của "
      f"{gia[KHOA]} đọc ra {float(mac_dinh[gia[KHOA]])}")
thu = pd.Series(["45.000", "1.250.000", "45.000 đ"])
ra = pd.to_numeric(thu, errors="coerce").tolist()
print("Bẫy pd.to_numeric với giá dạng chữ kiểu Việt Nam:")
for a, b in zip(thu, ra):
    print(f"  {a!r:<14}-> {b}")
