"""Lỗi hay gặp: so nửa tháng đang chạy với CẢ tháng trước.

Dùng lại các hàm của doanh_thu.py, chạy như thể hôm nay là 15/11/2026.
"""
import pandas as pd

import quy_dinh as qd
from doanh_thu import doc_file, ky_truoc, lam_sach, pt, so, theo_ngay, tong_ky

df = doc_file(qd.FILE)
df = df[df["luc"] < pd.Timestamp("2026-11-16")]
ngay = theo_ngay(lam_sach(df)[0])

tu, den = pd.Timestamp("2026-11-01"), pd.Timestamp("2026-11-15")
nay = tong_ky(ngay, tu, den)
dung = tong_ky(ngay, *ky_truoc(tu, den, False))
ca_thang = tong_ky(ngay, pd.Timestamp("2026-10-01"), pd.Timestamp("2026-10-31"))

print(f"Hôm nay 15/11/2026: doanh thu 01/11-15/11 là {so(nay['dt'])} đồng")
print(f"So với CẢ tháng 10 ({so(ca_thang['dt'])} đồng): "
      f"{pt(nay['dt'], ca_thang['dt'])}  <- so nhầm")
print(f"So với 01/10-15/10 ({so(dung['dt'])} đồng): "
      f"{pt(nay['dt'], dung['dt'])}  <- so đúng kỳ")
