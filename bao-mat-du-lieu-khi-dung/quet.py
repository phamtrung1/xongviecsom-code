"""Quét file khách hàng: có bao nhiêu dữ liệu nhạy cảm, nằm ở đâu."""
import json
import sys

import pandas as pd

from quy_tac import LOAI, quet_bang

FILE = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/khach_hang.csv"
df = pd.read_csv(FILE, dtype=str, keep_default_na=False)
ds = pd.DataFrame(quet_bang(df))
o_nhay_cam = ds[["dong", "cot"]].drop_duplicates().shape[0]
tong_o = df.size
print(f"Quét {FILE}: {len(df)} dòng x {len(df.columns)} cột = {tong_o} ô")
print(f"Phát hiện {len(ds)} mục nhạy cảm trong {o_nhay_cam} ô")
print(f"Số dòng có ít nhất 1 mục: {ds['dong'].nunique()}/{len(df)}")
dem = ds["loai"].value_counts()
print("Theo loại:")
for loai in LOAI:
    print(f"  {loai:<22}{dem.get(loai, 0):>4}")

theo_cot = ds.groupby("cot").size().sort_values(ascending=False)
print("Theo cột:")
for cot, n in theo_cot.items():
    print(f"  {cot:<22}{n:>4}")

# So với số đã cài sẵn khi tạo dữ liệu
dap_an = json.load(open("du_lieu/dap_an_cai_san.json", encoding="utf-8"))["dem"]
lech = {k: (dem.get(k, 0), v) for k, v in dap_an.items() if dem.get(k, 0) != v}
print("So với số đã cài sẵn:", "khớp hết" if not lech else f"lệch {lech}")

ghi_chu = ds[ds["cot"] == "Ghi chú"]
print(f"Riêng cột Ghi chú: {len(ghi_chu)} mục, "
      f"{ghi_chu['dong'].nunique()} dòng chứa dữ liệu nhạy cảm")

json.dump([{"label": k, "value": int(dem.get(k, 0))} for k in LOAI],
          open("phat_hien.json", "w", encoding="utf-8"), ensure_ascii=False)
ds.to_csv("bao_cao_quet.csv", index=False, encoding="utf-8")
