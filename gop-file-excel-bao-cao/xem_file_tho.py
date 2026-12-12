"""Xem file gốc 'y nguyên' trước khi làm gì: dòng thừa, tên cột, ô chữ/ô số."""
from collections import Counter
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from lam_sach import CHI_NHANH, COT_BAT_BUOC, TEN_COT, khoa, tim_dong_tieu_de

THU_MUC = Path("du_lieu")
FILE_MAU = "CT_doanhthu_T2.xlsx"


def hien_thi(o):
    """Ô chữ đặt trong dấu nháy, ô số để nguyên, ô trống để trống."""
    if o is None:
        return ""
    return f'"{o}"' if isinstance(o, str) else str(o)


# 1) Mở một file như người nhận file nhìn thấy: từng dòng, từng ô
sheet = load_workbook(THU_MUC / FILE_MAU).active
dong = list(sheet.iter_rows(values_only=True))
print(f"=== {FILE_MAU}: 8 dòng đầu và dòng cuối, y nguyên ===")
for so, cac_o in list(enumerate(dong, start=1))[:8] + [(len(dong), dong[-1])]:
    if so == len(dong):
        print("  ...")
    o_co_chu = [hien_thi(o) for o in cac_o]
    while o_co_chu and not o_co_chu[-1]:       # bỏ ô trống ở cuối dòng
        o_co_chu.pop()
    print(f"{so:>3} | " + " | ".join(o_co_chu))
print('("..." = ô kiểu CHỮ, không có nháy = ô kiểu SỐ)')

# 2) So dòng tên cột của cả 24 file, và cách gõ tên chi nhánh
kieu_cot, cach_go = Counter(), {}
for duong_dan in sorted(THU_MUC.glob("*.xlsx")):
    tho = pd.read_excel(duong_dan, header=None)
    i = tim_dong_tieu_de(tho)
    ten_cot = [o for o in tho.iloc[i] if TEN_COT.get(khoa(o)) in COT_BAT_BUOC]
    kieu_cot[" | ".join(ten_cot)] += 1
    cot_cn = [TEN_COT.get(khoa(o)) for o in tho.iloc[i]].index("chi_nhanh")
    for ten in tho.iloc[i + 1:, cot_cn].dropna():
        cach_go.setdefault(CHI_NHANH[khoa(ten)], set()).add(ten)

so_file = sum(kieu_cot.values())
print(f"=== Dòng tên cột của {so_file} file: {len(kieu_cot)} kiểu ===")
for kieu, dem in kieu_cot.most_common():
    print(f"  {dem} file: {kieu}")
so_cach = sum(len(v) for v in cach_go.values())
print(f"=== {so_cach} cách gõ tên cho {len(cach_go)} chi nhánh ===")
for ten_chuan in sorted(cach_go, key=lambda t: -len(cach_go[t])):
    print(f"  {ten_chuan:<8}: " + " | ".join(sorted(cach_go[ten_chuan])))
