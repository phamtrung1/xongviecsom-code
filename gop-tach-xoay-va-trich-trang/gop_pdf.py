"""GỘP: ghép các file đề nghị thanh toán theo đúng thứ tự trong bảng kê Excel.

Mỗi file thành một mục lục (bookmark) trong file gộp. File lỗi được bỏ qua và
liệt kê lại, file thừa trong thư mục được cảnh báo. File gốc giữ nguyên.
"""
import csv
from pathlib import Path

import pandas as pd
from pypdf import PdfWriter

from pdf_chung import mo_pdf, so_vn

THU_MUC = Path("du_lieu/de_nghi_thanh_toan")
BANG_KE = Path("du_lieu/bang_ke_T11.xlsx")
FILE_RA = Path("ket_qua/ho_so_thanh_toan_T11.pdf")
FILE_RA.parent.mkdir(exist_ok=True)

bang_ke = pd.read_excel(BANG_KE).sort_values("STT")
gop = PdfWriter()
bao_cao, bo_qua = [], []
for _, d in bang_ke.iterrows():
    ten_file = str(d["Tên file"]).strip()
    reader, loi = mo_pdf(THU_MUC / ten_file)
    if loi:
        bo_qua.append((d["STT"], ten_file, loi))
        continue
    trang_dau = len(gop.pages) + 1
    muc_luc = f"{d['STT']:02d}. {d['Nhà cung cấp']} - {so_vn(d['Số tiền'])} đ"
    gop.append(reader, outline_item=muc_luc)
    bao_cao.append([d["STT"], d["Nhà cung cấp"], len(reader.pages),
                    trang_dau, so_vn(d["Số tiền"])])

trong_bang_ke = set(bang_ke["Tên file"].str.strip())
thua = sorted(p.name for p in THU_MUC.glob("*.pdf")
              if p.name not in trong_bang_ke)

tong_trang = sum(d[2] for d in bao_cao)
assert len(gop.pages) == tong_trang, "Số trang file gộp không khớp!"
gop.add_metadata({"/Title": "Hồ sơ thanh toán tháng 11/2026"})
gop.write(FILE_RA)

with open("ket_qua/bao_cao_gop.csv", "w", newline="", encoding="utf-8") as f:
    ghi = csv.writer(f)
    ghi.writerow(["STT", "Nhà cung cấp", "Số trang", "Từ trang", "Số tiền (đ)"])
    ghi.writerows(bao_cao)
    for stt, ten_file, loi in bo_qua:
        ghi.writerow([stt, f"BỎ QUA: {ten_file}", 0, "-", loi])

print(f"Bảng kê: {len(bang_ke)} đề nghị · gộp được {len(bao_cao)} file")
print(f"File gộp: {FILE_RA} · {len(gop.pages)} trang ·"
      f" {len(bao_cao)} mục lục")
tien = sum(int(d["Số tiền"]) for _, d in bang_ke.iterrows()
           if d["STT"] in {b[0] for b in bao_cao})
print(f"Tổng tiền các đề nghị đã gộp: {so_vn(tien)} đ")
if bo_qua or thua:
    print("CẦN XỬ LÝ:")
for stt, ten_file, loi in bo_qua:
    print(f"  STT {stt}: {ten_file} -> {loi}")
for ten_file in thua:
    print(f"  Thừa (không có trong bảng kê, không gộp): {ten_file}")
