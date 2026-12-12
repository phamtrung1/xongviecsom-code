"""Đọc phieu_chi.xlsx, thêm cột "Số tiền bằng chữ", in mỗi phiếu ra PDF."""
import textwrap
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter

from doc_so import dinh_dang, doc_so_tien, kiem_tra_so_tien
from mau_phieu import tao_pdf, ve_phieu

wb = load_workbook("phieu_chi.xlsx")
ws = wb["Phiếu chi"]
tieu_de = [o.value for o in ws[1]]
cot_tien = tieu_de.index("Số tiền")                 # tìm cột theo tên
cot_chu = len(tieu_de) + 1                          # cột mới ở cuối bảng
ws.cell(1, cot_chu, "Số tiền bằng chữ")
ws.column_dimensions[get_column_letter(cot_chu)].width = 52
to_do = PatternFill("solid", fgColor="FFC7CE")      # tô đỏ ô bị lỗi

hop_le, loi = [], []
for dong in ws.iter_rows(min_row=2):
    p = {ten: o.value for ten, o in zip(tieu_de, dong)}
    o_chu = ws.cell(dong[0].row, cot_chu)
    try:
        p["Số tiền"] = dong[cot_tien].value = kiem_tra_so_tien(p["Số tiền"])
        p["Số tiền bằng chữ"] = o_chu.value = doc_so_tien(p["Số tiền"])
        hop_le.append(p)
    except ValueError as e:                         # phiếu lỗi: ghi rõ, bỏ qua
        o_chu.value = f"LỖI: {e}"
        o_chu.fill = to_do
        loi.append(f"{p['Số phiếu']}: {e}")
wb.save("phieu_chi_co_chu.xlsx")

thu_muc = Path("phieu_chi_pdf")
thu_muc.mkdir(exist_ok=True)
gop = tao_pdf()                                 # một file nhiều trang để in
for p in hop_le:
    rieng = tao_pdf()                           # mỗi phiếu một file riêng
    ve_phieu(rieng, p)
    rieng.output(str(thu_muc / f"{p['Số phiếu']}.pdf"))
    ve_phieu(gop, p)
gop.output("in_mot_lan.pdf")

tong = sum(p["Số tiền"] for p in hop_le)
print(f"Đọc {ws.max_row - 1} phiếu từ phieu_chi.xlsx")
for dong in loi:
    print("  Bỏ qua", dong)
print(f"Đã in {len(hop_le)} phiếu: thư mục {thu_muc}/ và file in_mot_lan.pdf")
print(f"Tổng tiền đã in: {dinh_dang(tong)} đồng")
print(textwrap.fill(f"Bằng chữ: {doc_so_tien(tong)}", 78))
print("Đã lưu cột mới vào phieu_chi_co_chu.xlsx")
