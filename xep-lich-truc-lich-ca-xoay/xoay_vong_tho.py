"""Cách ngây thơ: chia lần lượt theo danh sách, ai đến lượt thì vào ca."""
import json

from luat import (cac_ngay, chenh_lech, doc_du_lieu, kiem_tra, nhu_cau,
                  thong_ke)
from quy_dinh import FILE_NGHI, FILE_NHAN_VIEN

nv, nghi = doc_du_lieu(FILE_NHAN_VIEN, FILE_NGHI)
ds = list(nv)
lich, luot = {}, 0
for ngay in cac_ngay():
    for ca in ["S", "C", "Đ"]:
        for _ in range(nhu_cau(ngay)[ca]):
            lich[(ds[luot % len(ds)], ngay)] = ca     # đến lượt ai thì người đó
            luot += 1

print(f"Xoay vòng theo danh sách: {len(lich)} ca cho {len(ds)} người")
loi = kiem_tra(lich, nv, nghi)
for luat, ds_loi in loi.items():
    vi_du = f"  vd: {ds_loi[0]}" if ds_loi else ""
    print(f"  {luat:<32}{len(ds_loi):>3}{vi_du}")
print(f"Tổng vi phạm: {sum(len(x) for x in loi.values())}")
tk = thong_ke(lich, nv)
for cot, ten in [("Tổng", "tổng ca"), ("Đ", "ca đêm"),
                 ("Cuối tuần", "ca cuối tuần")]:
    a, b = chenh_lech(tk, nv, cot)
    print(f"  {ten:<14}ít nhất {a:>2}, nhiều nhất {b:>2}")
print("  Ca đêm từng người: " + ", ".join(
    f"{nv[m]['Họ tên'].split()[-1]} {tk[m]['Đ']}" for m in nv))
with open("ca_dem_tho.json", "w", encoding="utf-8") as f:     # cho biểu đồ
    json.dump([{"label": nv[m]["Họ tên"], "value": tk[m]["Đ"]} for m in nv],
              f, ensure_ascii=False)
