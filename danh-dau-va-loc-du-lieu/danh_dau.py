"""Đánh dấu và lọc ô thiếu trong file đơn hàng, ghi ra file Excel.

Chạy:  python danh_dau.py  [đường dẫn file .csv hoặc .xlsx]
"""
import sys

import pandas as pd

import quy_dinh as qd
from thieu import doc_file, o_khong_phai_so, o_thieu, so
from xuat_excel import ghi_excel

FILE = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/don_hang_T10_2026.csv"
RA = "don_hang_T10_da_danh_dau.xlsx"

# 1. ĐỌC FILE VÀ TÌM Ô THIẾU
df = doc_file(FILE)
thieu = o_thieu(df)[qd.BAT_BUOC]
sai = o_khong_phai_so(df, thieu)
loi = thieu | sai
print(f"Đọc {FILE}: {so(len(df))} đơn, {len(df.columns)} cột")
print("Ô thiếu theo từng cột bắt buộc:")
for cot in qd.BAT_BUOC:
    print(f"  {cot:<12}{int(thieu[cot].sum()):>3} ô")
print(f"Ô có chữ, không phải số: {int(sai.values.sum())} ô")
print(f"Ghi chú để trống: {int(df['Ghi chú'].str.strip().eq('').sum())} ô, "
      "không tính là thiếu")


# 2. MỖI DÒNG MỘT CÂU MÔ TẢ VẤN ĐỀ
def mo_ta(i):
    phan = []
    if thieu.loc[i].any():
        phan.append("Thiếu " + ", ".join(thieu.columns[thieu.loc[i]]))
    if sai.loc[i].any():
        phan.append("Không phải số: " + ", ".join(sai.columns[sai.loc[i]]))
    return "; ".join(phan)


# 3. LỌC: ĐỦ DỮ LIỆU VÀ CẦN BỔ SUNG
co_van_de = loi.any(axis=1)
du = df[~co_van_de].copy()
for cot in qd.COT_SO:
    du[cot] = du[cot].astype(int)
du["Ghi chú"] = du["Ghi chú"].replace("", pd.NA)
can = df[co_van_de].copy()
can.insert(0, "Dòng gốc", can.index + 2)         # số dòng trong file nguồn
can["Vấn đề"] = [mo_ta(i) for i in can.index]
can["Người bổ sung"] = ""
print(f"Đơn đủ dữ liệu : {so(len(du))}/{so(len(df))}")
print(f"Đơn cần bổ sung: {so(len(can))}/{so(len(df))}")
tang = (df["Đơn giá"].str.strip() == "0").sum()
print(f"Đơn giá bằng 0 vẫn hợp lệ: {int(tang)} đơn (hàng tặng kèm)")

# 4. GHI EXCEL: 4 SHEET, Ô LỖI TÔ MÀU
tom_tat = pd.DataFrame({
    "Cột": qd.BAT_BUOC,
    "Ô thiếu": [int(thieu[c].sum()) for c in qd.BAT_BUOC],
    "Không phải số": [int(sai[c].sum()) for c in qd.BAT_BUOC]})
ghi_chu = pd.DataFrame({"Mục": ["File nguồn", "Cột bắt buộc",
                                "Cách viết coi là chưa có", "Màu cam",
                                "Màu vàng"],
                        "Nội dung": [FILE, ", ".join(qd.BAT_BUOC),
                                     ", ".join(repr(t) for t in
                                               sorted(qd.TOKEN_THIEU)),
                                     "ô thiếu", "ô có chữ, không phải số"]})
ghi_excel(RA, du, can, thieu.loc[can.index], sai.loc[can.index],
          tom_tat, ghi_chu)
print(f"Đã ghi {RA} (4 sheet):")
print("  Cần bổ sung, Đủ dữ liệu, Tóm tắt, Ghi chú")
