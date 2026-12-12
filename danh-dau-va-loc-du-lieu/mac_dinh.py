"""So sánh: isna() của pandas (cách đọc mặc định) và quy định của mình."""
import pandas as pd

import quy_dinh as qd
from thieu import doc_file, o_thieu

FILE = "du_lieu/don_hang_T10_2026.csv"
macdinh = pd.read_csv(FILE, encoding="utf-8-sig")        # đọc mặc định
chu = doc_file(FILE)                                     # đọc mọi ô là chữ
thieu = o_thieu(chu)[qd.BAT_BUOC]

print(f"{'Cột':<12}{'isna() mặc định':>17}{'theo quy định':>15}")
tong_a = tong_b = 0
for cot in qd.BAT_BUOC:
    a, b = int(macdinh[cot].isna().sum()), int(thieu[cot].sum())
    tong_a, tong_b = tong_a + a, tong_b + b
    print(f"{cot:<12}{a:>17}{b:>15}")
print(f"{'Tổng':<12}{tong_a:>17}{tong_b:>15}")

na = chu["Mã tỉnh"] == "NA"
print(f"Mã tỉnh NA (Nghệ An): {int(na.sum())} dòng, pandas mặc định "
      f"đọc thành NaN: {int(macdinh.loc[na, 'Mã tỉnh'].isna().sum())} dòng")
dau_cach = sum(int(((chu[c] != "") & (chu[c].str.strip() == "")).sum())
               for c in qd.BAT_BUOC)
bat = sum(int((macdinh[c].isna() & (chu[c] != "")
               & (chu[c].str.strip() == "")).sum()) for c in qd.BAT_BUOC)
print(f"Ô chỉ có dấu cách: {dau_cach} ô, isna() bắt được: {bat} ô")
