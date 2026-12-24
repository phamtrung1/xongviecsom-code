"""Thử từng hàm với những trường hợp khó trước khi chạy cho cả shop."""
import pandas as pd

import quy_dinh as q
from ke_hoach import (doc_don_hang, doc_san_pham, khoa_ma, thap_phan,
                      toc_do_ban, tinh_mot_san_pham)

don, _ = doc_don_hang("don_hang.csv")
sp, _ = doc_san_pham("san_pham.csv")
het = pd.read_csv("het_hang.csv", dtype=str)
ngay_het = pd.to_datetime(het["Ngày"], format="%d/%m/%Y")

print("1) Mã sản phẩm gõ lệch:")
for ma in ["sp-03", " SP-03", "SP-03 "]:
    print(f"   {ma!r:9} -> {khoa_ma(ma)!r}")

ten = dict(zip(sp["Mã SP"], sp["Tên sản phẩm"]))

print(f"2) Ngày hết hàng, {ten['SP-04']} (28 ngày gần nhất):")
td_sai, n_sai, _ = toc_do_ban(don, "SP-04", q.NGAY_CHOT)
td_dung, n_dung, _ = toc_do_ban(don, "SP-04", q.NGAY_CHOT, het_hang=ngay_het)
print(f"   chia cho {n_sai} ngày:  {thap_phan(td_sai)} cái/ngày")
print(f"   chia cho {n_dung} ngày:  {thap_phan(td_dung)} cái/ngày")

print(f"3) Ngày khuyến mãi 12/12, {ten['SP-07']}:")
td_km, n_km, _ = toc_do_ban(don, "SP-07", q.NGAY_CHOT)
td_bo, n_bo, _ = toc_do_ban(don, "SP-07", q.NGAY_CHOT,
                            loai_tru=q.NGAY_LOAI_TRU)
print(f"   tính cả 12/12 ({n_km} ngày): {thap_phan(td_km)} cái/ngày")
print(f"   bỏ ngày 12/12 ({n_bo} ngày): {thap_phan(td_bo)} cái/ngày")

print(f"4) Hàng đang về, {ten['SP-02']}:")
dong = sp[sp["Mã SP"] == "SP-02"].iloc[0]
td, _, _ = toc_do_ban(don, "SP-02", q.NGAY_CHOT, loai_tru=q.NGAY_LOAI_TRU)
for co_tinh in (False, True):
    r = tinh_mot_san_pham(dong["Tồn kho"], dong["Đang về"],
                          dong["Giao hàng (ngày)"], dong["Lô nhập"], td,
                          q.NGAY_CHOT, tinh_dang_ve=co_tinh)
    nhan = "có" if co_tinh else "không"
    print(f"   {nhan} tính hàng đang về: còn bán "
          f"{thap_phan(r['con_ban'])} ngày -> {r['trang_thai']}")
