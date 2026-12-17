"""So sánh với hai cách làm nhanh hay gặp: cộng cả đơn hủy/trả hàng,
và không chuẩn hóa mã nhân viên. Xem mỗi cách làm lệch kết quả bao nhiêu."""
import pandas as pd

from bao_cao_kpi import COT, lam_bao_cao, pt, tinh_kpi, tong_hop, vn

ct, dh, don, *_, dung, la = lam_bao_cao()

# Cách 1: cộng mọi dòng trong file, không lọc trạng thái, không lọc ngày
sai1 = tinh_kpi(tong_hop(dh, ct)[0])
# Cách 2: lọc đúng đơn, nhưng giữ nguyên mã NV như trong file xuất
tho = pd.read_csv("du_lieu/don_hang_T11_2026.csv", dtype=str)
lech_ma = (tho["Mã NV"] != tho["Mã NV"].str.strip().str.upper()
           .str.replace(" ", "")).sum()
don_tho = don.copy()
don_tho["Mã NV"] = tho.loc[don.index, "Mã NV"]
sai2 = tinh_kpi(tong_hop(don_tho, ct)[0])
mat = don.loc[~don_tho["Mã NV"].isin(ct["Mã NV"]) & don["Mã NV"].isin(
    ct["Mã NV"]), "Doanh thu"]

ghep = dung[["Mã NV", "Họ tên", "% DS", "Hạng"]].merge(
    sai1[["Mã NV", "% DS", "Hạng"]], on="Mã NV", suffixes=("", " sai"))
dat = lambda s: (s >= 1).sum()
print("Cách 1: cộng cả đơn hủy, trả hàng và đơn ngoài tháng")
print(f"  đạt 100% doanh số: đúng {dat(ghep['% DS'])} người, "
      f"cách 1 ra {dat(ghep['% DS sai'])} người")
co_hang = ghep.dropna(subset=["Hạng"])
doi = co_hang[co_hang["Hạng"] != co_hang["Hạng sai"]]
print(f"  {len(doi)}/{len(co_hang)} người bị đổi thứ hạng")
oan = ghep[(ghep["% DS"] < 1) & (ghep["% DS sai"] >= 1)]
for _, r in oan.head(3).iterrows():
    print(f"  {r['Họ tên']:<20} thật {pt(r['% DS']):>6}  "
          f"cách 1 {pt(r['% DS sai']):>6}")
print("Cách 2: không chuẩn hóa mã NV (viết thường, thừa dấu cách)")
print(f"  {lech_ma} dòng mã lệch, {len(mat)} đơn hoàn thành bị bỏ sót, "
      f"{vn(mat.sum())} đồng")
g2 = dung[["Mã NV", "Hạng"]].merge(sai2[["Mã NV", "Hạng"]], on="Mã NV",
                                   suffixes=("", " sai")).dropna()
print(f"  {(g2['Hạng'] != g2['Hạng sai']).sum()} người bị đổi thứ hạng")
