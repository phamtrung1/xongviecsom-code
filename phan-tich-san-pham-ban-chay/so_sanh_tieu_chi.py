"""Cùng một dữ liệu, phân loại ABC theo 3 tiêu chí: doanh thu, lãi gộp,
số lượng bán. Mã nào đổi nhóm khi đổi tiêu chí?"""
import pandas as pd

import cau_hinh as ch
from abc_ham import (cong_theo_ma, doc_danh_muc, doc_don, loc_don,
                     phan_loai_abc, so)

dm = doc_danh_muc()
don, _ = loc_don(doc_don(ch.FILE_DON), dm)
bang = cong_theo_ma(don, dm)

TIEU_CHI = {"doanh_thu": "Theo doanh thu", "lai_gop": "Theo lãi gộp",
            "sl_ban": "Theo số lượng"}

nhom = {}
for cot in TIEU_CHI:
    b = phan_loai_abc(bang, cot).set_index("ma_sp")
    nhom[cot] = b["nhom"]
kq = bang.set_index("ma_sp").join(pd.DataFrame(nhom).add_prefix("nhom_"))
kq["bien_lai"] = kq["lai_gop"] / kq["doanh_thu"]

print("Số mã nhóm A theo từng tiêu chí:")
for cot, ten in TIEU_CHI.items():
    a = kq[kq["nhom_" + cot] == "A"]
    print(f"  {ten:<16}{len(a):>3} mã, chiếm "
          f"{so(a[cot].sum() / kq[cot].sum() * 100, 1)}% {ten[5:]}")
print(f"Lãi gộp cả kỳ: {so(kq['lai_gop'].sum())} đồng, biên lãi gộp "
      f"{so(kq['lai_gop'].sum() / kq['doanh_thu'].sum() * 100, 1)}%")

print("Bảng chéo: hàng = nhóm theo doanh thu, cột = nhóm theo lãi gộp")
cheo = pd.crosstab(kq["nhom_doanh_thu"], kq["nhom_lai_gop"])
cheo = cheo.reindex(index=["A", "B", "C", ch.KHONG_BAN],
                    columns=["A", "B", "C", ch.KHONG_BAN], fill_value=0)
print(f"{'':<11}" + "".join(f"{c:>10}" for c in cheo.columns))
for h, r in cheo.iterrows():
    print(f"{h:<11}" + "".join(f"{v:>10}" for v in r))

lech = kq[(kq["nhom_doanh_thu"] != kq["nhom_lai_gop"]) &
          (kq["nhom_doanh_thu"] != ch.KHONG_BAN)]
lech = lech.sort_values("doanh_thu", ascending=False)
print(f"{len(lech)} mã đổi nhóm khi chuyển từ doanh thu sang lãi gộp, "
      "ví dụ:")
for ma, r in lech.head(4).iterrows():
    print(f"  {ma} {r['ten_sp'][:24]:<25}DT {r['nhom_doanh_thu']} -> "
          f"lãi {r['nhom_lai_gop']}, biên lãi {so(r['bien_lai'] * 100, 1)}%")

xem = lech.head(8).reset_index()
pd.DataFrame({"Mã SP": xem["ma_sp"], "Tên sản phẩm": xem["ten_sp"],
              "Doanh thu": xem["doanh_thu"].map(so),
              "Biên lãi gộp": (xem["bien_lai"] * 100).map(
                  lambda v: so(v, 1) + "%"),
              "Nhóm theo DT": xem["nhom_doanh_thu"],
              "Nhóm theo lãi": xem["nhom_lai_gop"],
              "Nhóm theo SL": xem["nhom_sl_ban"]}).to_csv("doi_nhom.csv",
                                                          index=False)
print("Đã ghi doi_nhom.csv (8 mã đổi nhóm có doanh thu cao nhất)")
