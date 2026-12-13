"""Mở lại file Excel vừa tạo và kiểm tra ngược từng giá đề xuất:
bóc tách lại đủ phí ở đúng giá đó, và ở giá thấp hơn 1.000 đ."""
from decimal import Decimal as D

import pandas as pd

from cong_thuc import boc_tach, pt
from phi_san import LAM_TRON, SAN

FILE = "gia_ban_de_xuat.xlsx"
wb = pd.read_excel(FILE, sheet_name=None)
print(f"Đọc lại {FILE}:")
for ten, bang in wb.items():
    print(f"  {ten:<16}{len(bang):>3} dòng x {len(bang.columns)} cột")

kq = wb["Giá đề xuất"]
dat = nho_nhat = tong = 0
sat = []                                    # biên sau làm tròn, theo từng giá
for _, r in kq.iterrows():
    muc = D(str(r["Biên mong muốn"]))
    for san in SAN:
        gia = int(r[f"Giá {san}"])
        _, _, b = boc_tach(gia, int(r["Giá vốn"]), san)
        _, _, b_thap = boc_tach(gia - LAM_TRON, int(r["Giá vốn"]), san)
        tong += 1
        dat += b >= muc
        nho_nhat += b_thap < muc
        sat.append(b - muc)
print(f"Kiểm tra ngược {tong} giá ({len(kq)} sản phẩm x {len(SAN)} sàn):")
print(f"  Đạt biên mong muốn trở lên       : {dat}/{tong}")
print(f"  Bớt 1.000 đ là xuống dưới mục tiêu: {nho_nhat}/{tong}")
print(f"  Biên dư ra do làm tròn lên: từ {pt(min(sat), 2)} "
      f"đến {pt(max(sat), 2)}")
