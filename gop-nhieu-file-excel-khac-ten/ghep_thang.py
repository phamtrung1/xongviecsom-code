"""Thử cách nhanh nhất: ghép thẳng 8 file, không khớp tên cột. Xem nó hỏng ra sao."""
import csv
from pathlib import Path

import pandas as pd

from khop_cot import so_vn

cac_bang = [pd.read_excel(f).assign(File=f.name)
            for f in sorted(Path("du_lieu").glob("*.xlsx"))]
ghep = pd.concat(cac_bang, ignore_index=True)

so_o = ghep.drop(columns="File").size
o_trong = int(ghep.drop(columns="File").isna().sum().sum())
print(f"Ghép thẳng {len(cac_bang)} file: {len(ghep)} dòng x "
      f"{len(ghep.columns) - 1} cột")
ty_le = f"{o_trong / so_o * 100:.1f}".replace(".", ",")
print(f"Ô trống: {so_vn(o_trong)}/{so_vn(so_o)} ô = {ty_le}%")

cot_sdt = [c for c in ghep.columns
           if any(t in c.lower() for t in ("sđt", "điện thoại", "phone",
                                           "di động", "đt", "so_dt"))]
print(f"Số điện thoại nằm rải trong {len(cot_sdt)} cột:")
print("  " + " | ".join(cot_sdt[:5]))
print("  " + " | ".join(cot_sdt[5:]))

no_cot_chuan = ghep["Số tiền nợ"].sum()
co_gia_tri = ghep["Số tiền nợ"].notna().sum()
print(f"Cộng cột 'Số tiền nợ': {so_vn(no_cot_chuan)} đồng "
      f"(chỉ {co_gia_tri}/{len(ghep)} dòng có số)")

# Lưu 6 dòng của 3 file khác nhau, vài cột SĐT, để xem trên màn hình
mau = pd.concat([ghep[ghep["File"] == f].head(2) for f in
                 ["CongNo_HaNoi_T11.xlsx", "Cong no Hai Phong thang 11.xlsx",
                  "NhaTrang_AR_Nov.xlsx"]])
cot_xem = ["Mã KH", "Mã khách hàng", "Customer ID", "SĐT", "Số điện thoại",
           "Phone", "Số tiền nợ"]
with open("bang_ghep_thang.csv", "w", newline="", encoding="utf-8") as f:
    ghi = csv.writer(f)
    ghi.writerow(cot_xem)
    for _, r in mau.iterrows():
        ghi.writerow(["(trống)" if pd.isna(r[c]) else
                      (so_vn(r[c]) if c == "Số tiền nợ" else
                       (int(r[c]) if isinstance(r[c], float) else r[c]))
                      for c in cot_xem])
