"""Chạy cả 3 phiên bản trên CÙNG một file thật, so kết quả cạnh nhau."""
import importlib

import pandas as pd

from phieu_yeu_cau import NGAY_BAO_CAO

tu = pd.read_csv("du_lieu/tam_ung.csv", dtype=str, keep_default_na=False)
hu = pd.read_csv("du_lieu/hoan_ung.csv", dtype=str, keep_default_na=False)
ngay_bc = pd.to_datetime(NGAY_BAO_CAO, format="%d/%m/%Y")
tr = lambda x: f"{x / 1e6:,.1f}".replace(",", " ").replace(".", ",")

dong = []
for ten in ["ban_1", "ban_2", "ban_3"]:
    ra = importlib.import_module(ten).xu_ly(tu, hu, ngay_bc)
    qua = ra[ra["Trạng thái"] == "Quá hạn"]
    dong.append([ten.replace("ban_", "Bản "), len(qua),
                 tr(qua["Còn phải hoàn"].sum()),
                 int((ra["Trạng thái"] == "Cần xem").sum()),
                 int((ra["Trạng thái"] == "Đã xong").sum())])
bang = pd.DataFrame(dong, columns=["Phiên bản", "Khoản quá hạn",
                                   "Tiền quá hạn (triệu đồng)", "Cần xem",
                                   "Đã xong"])
bang.to_csv("so_sanh.csv", index=False)
print(f"Cùng file {len(tu)} khoản tạm ứng, ngày báo cáo {NGAY_BAO_CAO}:")
print(f"  {'Phiên bản':<10}{'Quá hạn':>9}{'Tiền quá hạn':>15}"
      f"{'Cần xem':>9}{'Đã xong':>9}")
for p, q, t, c, x in dong:
    print(f"  {p:<10}{q:>9}{t + ' tr':>15}{c:>9}{x:>9}")
