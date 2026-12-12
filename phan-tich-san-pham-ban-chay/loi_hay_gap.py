"""Hai lỗi hay gặp khi làm phân tích ABC, chạy trên cùng dữ liệu:
1) cộng cả đơn hủy, đơn hoàn;  2) cộng theo TÊN sản phẩm thay vì MÃ."""
import cau_hinh as ch
from abc_ham import (cong_theo_ma, doc_danh_muc, doc_don, loc_don,
                     phan_loai_abc, so)

dm = doc_danh_muc()
tat_ca = doc_don(ch.FILE_DON)
don, _ = loc_don(tat_ca, dm)
dung = phan_loai_abc(cong_theo_ma(don, dm), "doanh_thu").set_index("ma_sp")

# LỖI 1: KHÔNG LỌC TRẠNG THÁI ĐƠN
sai = phan_loai_abc(cong_theo_ma(tat_ca, dm), "doanh_thu").set_index("ma_sp")
print("LỖI 1: cộng cả đơn đã hủy và đơn hoàn hàng")
print(f"  Doanh thu bị đội lên: {so(tat_ca['doanh_thu'].sum())} so với "
      f"{so(don['doanh_thu'].sum())} đồng")
doi = dung.index[dung["nhom"] != sai.loc[dung.index, "nhom"]]
print(f"  {len(doi)} mã bị xếp sai nhóm:")
for ma in doi:
    print(f"  {ma} {dung.loc[ma, 'ten_sp'][:22]:<23}đúng: hạng "
          f"{dung.loc[ma, 'hang']:>2}, nhóm {dung.loc[ma, 'nhom']} | sai: "
          f"hạng {sai.loc[ma, 'hang']:>2}, nhóm {sai.loc[ma, 'nhom']}")
c = tat_ca[tat_ca["ma_sp"] == "MA-004"]
hoan = (c["trang_thai"] != "Giao thành công").mean()
print(f"  MA-004: {len(c)} dòng, {so(hoan * 100, 1)}% bị hủy hoặc hoàn hàng")
print(f"  MA-004 đúng: hạng {dung.loc['MA-004', 'hang']}, "
      f"{so(dung.loc['MA-004', 'doanh_thu'])} đồng | sai: hạng "
      f"{sai.loc['MA-004', 'hang']}, {so(sai.loc['MA-004', 'doanh_thu'])}")

# LỖI 2: CỘNG THEO TÊN SẢN PHẨM
theo_ten = (don.groupby("Tên sản phẩm", as_index=False)["doanh_thu"].sum()
               .rename(columns={"Tên sản phẩm": "ma_sp"}))
theo_ten = phan_loai_abc(theo_ten, "doanh_thu").set_index("ma_sp")
print("LỖI 2: cộng theo tên sản phẩm thay vì mã sản phẩm")
print(f"  {don['ma_sp'].nunique()} mã có bán nhưng ra "
      f"{len(theo_ten)} tên khác nhau")
ma2 = don[don["ma_sp"] == "MA-002"]
print(f"  MA-002 đúng: hạng {dung.loc['MA-002', 'hang']}, nhóm "
      f"{dung.loc['MA-002', 'nhom']}, {so(ma2['doanh_thu'].sum())} đồng")
for ten in ma2["Tên sản phẩm"].unique():
    r = theo_ten.loc[ten]
    print(f"  bị tách: {ten[:26]:<27}hạng {r['hang']:>2}, nhóm {r['nhom']}, "
          f"{so(r['doanh_thu'])} đồng")
