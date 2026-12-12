"""Phân loại ABC riêng cho từng tháng: nhóm của mỗi mã có giữ nguyên không?"""
import pandas as pd

import cau_hinh as ch
from abc_ham import (cong_theo_ma, doc_danh_muc, doc_don, loc_don,
                     phan_loai_abc, so)

dm = doc_danh_muc()
don, _ = loc_don(doc_don(ch.FILE_DON), dm)
don["thang"] = "T" + don["ngay"].str[3:5]

cot = {}
for thang, phan in don.groupby("thang"):
    b = phan_loai_abc(cong_theo_ma(phan, dm), "doanh_thu")
    cot[thang] = b.set_index("ma_sp")["nhom"]
    a = b[b["nhom"] == "A"]
    print(f"{thang}/2026: doanh thu {so(phan['doanh_thu'].sum()):>12} đồng, "
          f"{len(a):>2} mã nhóm A, {(b['nhom'] == ch.KHONG_BAN).sum():>2} mã "
          "không bán")

bang = pd.DataFrame(cot)
co_ban = bang[(bang != ch.KHONG_BAN).any(axis=1)]
giu = co_ban[co_ban.nunique(axis=1) == 1]
print(f"{len(co_ban)} mã có bán: {len(giu)} mã giữ nguyên nhóm cả 3 tháng, "
      f"{len(co_ban) - len(giu)} mã đổi nhóm")
for nhom in ["A", "B", "C"]:
    print(f"  Giữ nguyên nhóm {nhom}: {(giu.iloc[:, 0] == nhom).sum()} mã")
a_luc_nao = co_ban[(co_ban == "A").any(axis=1)]
a_ca_quy = a_luc_nao[(a_luc_nao == "A").all(axis=1)]
print(f"  Từng vào nhóm A ít nhất 1 tháng: {len(a_luc_nao)} mã, "
      f"trong đó {len(a_ca_quy)} mã A cả 3 tháng")

doi = co_ban.drop(giu.index).join(dm.set_index("ma_sp")["ten_sp"])
xem = doi[(doi[list(cot)] == "A").any(axis=1)].head(6).reset_index()
xem.rename(columns={"ma_sp": "Mã SP", "ten_sp": "Tên sản phẩm"})[
    ["Mã SP", "Tên sản phẩm"] + list(cot)].to_csv("theo_thang.csv",
                                                   index=False)
print("Ví dụ mã đổi nhóm giữa các tháng:")
for _, r in xem.iterrows():
    print(f"  {r['ma_sp']} {r['ten_sp'][:28]:<29}" +
          "  ".join(f"{t}: {r[t]}" for t in cot))
