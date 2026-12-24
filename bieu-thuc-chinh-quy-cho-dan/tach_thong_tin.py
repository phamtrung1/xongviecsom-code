"""Tách mã đơn, SĐT, email, MST từ cột Ghi chú, ghi ra file Excel 2 sheet.
Cách chạy: python tach_thong_tin.py [đường dẫn file .xlsx]"""
import sys
import unicodedata
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

from mau_regex import tach

FILE = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/nhat_ky_cskh_T11_2026.xlsx"
COT = "Ghi chú"
RA = "ket_qua_tach_T11_2026.xlsx"
CAC_COT = ["Mã đơn", "SĐT", "Email", "MST", "Hủy", "Cần kiểm tra"]

df = pd.read_excel(FILE, dtype={COT: str})
if COT not in df.columns:
    print(f"LỖI: {FILE} không có cột '{COT}'.")
    print(f"  Các cột đang có: {', '.join(map(str, df.columns))}")
    print(f"  Cách sửa: đổi biến COT thành đúng tên cột ghi chú của bạn.")
    sys.exit(1)
df[COT] = df[COT].fillna("")
nfd = (df[COT] != df[COT].map(lambda s: unicodedata.normalize("NFC", s)))
ket_qua = pd.DataFrame(df[COT].map(tach).tolist())
bang = pd.concat([df, ket_qua], axis=1)
can_xem = bang[bang["Cần kiểm tra"] != ""]

with pd.ExcelWriter(RA, engine="openpyxl") as ghi:
    for ten, b in [("Đã tách", bang), ("Cần kiểm tra", can_xem)]:
        b.to_excel(ghi, sheet_name=ten, index=False)
        ws = ghi.sheets[ten]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for o in ws[1]:
            o.font = Font(bold=True, color="FFFFFF")
            o.fill = PatternFill("solid", fgColor="1F6F54")
        for chu, rong in zip("ABCDEFGHIJ", [6, 11, 10, 60, 18, 24, 32, 18, 6, 34]):
            ws.column_dimensions[chu].width = rong
        for o in ws["D"][1:]:
            o.alignment = Alignment(wrap_text=True, vertical="top")

dem = lambda cot: (bang[cot] != "").sum()
tong = lambda cot: bang[cot].str.split(", ").explode().ne("").sum()
print(f"Đọc {FILE}: {len(df)} dòng ghi chú")
print(f"  Dòng ở dạng NFD, đã chuẩn hóa về NFC: {nfd.sum()}")
print(f"  Mã đơn : {tong('Mã đơn'):>3} mã   ở {dem('Mã đơn'):>3} dòng")
print(f"  SĐT    : {tong('SĐT'):>3} số   ở {dem('SĐT'):>3} dòng")
print(f"  Email  : {tong('Email'):>3} địa chỉ ở {dem('Email'):>3} dòng")
print(f"  MST    : {tong('MST'):>3} mã   ở {dem('MST'):>3} dòng")
print(f"  Yêu cầu hủy đơn: {dem('Hủy')} dòng")
print(f"Cần kiểm tra: {len(can_xem)} dòng")
ly_do = can_xem["Cần kiểm tra"].str.split("; ").explode().str.split(":").str[0]
for ten, n in ly_do.value_counts().items():
    print(f"  {ten:<26}: {n}")
print(f"Đã ghi {RA}: sheet Đã tách {len(bang)} dòng, "
      f"Cần kiểm tra {len(can_xem)} dòng")

dap_an = Path(FILE).parent / "dap_an.csv"
if dap_an.exists():                     # chỉ có với dữ liệu mẫu của video
    da = pd.read_csv(dap_an, dtype=str, keep_default_na=False)
    khop = (bang[CAC_COT].astype(str).values == da[CAC_COT].values).all(axis=1)
    print(f"So với đáp án lúc tạo dữ liệu: khớp {khop.sum()}/{len(da)} dòng")
    for i in bang.index[~khop][:3]:
        print(f"  Lệch dòng {bang.at[i, 'STT']}: {bang.at[i, COT][:60]}")
