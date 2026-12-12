"""Gộp các sheet tháng trong 1 file Excel thành 1 bảng dữ liệu chuẩn."""
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from ghi_excel import ghi_ket_qua
from quy_tac import (COT_CHUAN, NAM, TEN_COT, TEN_HIEN, doc_ngay, doc_tien,
                     khoa, so_vn, thang_tu_ten_sheet, tim_dong_tieu_de)

FILE = Path(sys.argv[1] if len(sys.argv) > 1 else "du_lieu/chi_phi_2026.xlsx")
KET_QUA = Path("chi_phi_da_gop.xlsx")

# 1) Danh sách sheet kèm trạng thái ẩn/hiện (pandas không cho biết điều này)
wb = load_workbook(FILE)
trang_thai = {ws.title: ws.sheet_state for ws in wb.worksheets}

cac_bang, nhat_ky, loi, da_co = [], [], [], {}
for ten, tt in trang_thai.items():
    thang = thang_tu_ten_sheet(ten)
    if tt != "visible":
        nhat_ky.append([ten, "Bỏ qua", 0, "sheet đang ẩn"])
        continue
    if thang is None:
        nhat_ky.append([ten, "Bỏ qua", 0, "không phải sheet tháng"])
        continue
    if thang in da_co:
        loi.append(f"'{da_co[thang]}' và '{ten}' cùng là tháng {thang}")
        continue
    da_co[thang] = ten

    # 2) Đọc thô, tự tìm dòng tên cột, đổi sang tên chuẩn
    tho = pd.read_excel(FILE, sheet_name=ten, header=None)
    i = tim_dong_tieu_de(tho)
    if i is None:
        loi.append(f"'{ten}': không thấy dòng tên cột trong 10 dòng đầu")
        continue
    ten_cot = [TEN_COT.get(khoa(o), f"thua_{j}")
               for j, o in enumerate(tho.iloc[i])]
    thieu = [TEN_HIEN[c] for c in COT_CHUAN if c not in ten_cot]
    if thieu:
        loi.append(f"'{ten}': thiếu cột {', '.join(thieu)}")
        continue
    cot_thua = [str(o) for o, c in zip(tho.iloc[i], ten_cot)
                if c.startswith("thua_") and pd.notna(o)]

    # 3) Chỉ giữ dòng có số phiếu: bỏ dòng trống và dòng "Cộng tháng"
    bang = tho.iloc[i + 1:].set_axis(ten_cot, axis=1)
    bang = bang[bang["so_phieu"].notna()][COT_CHUAN].copy()
    if bang.empty:
        nhat_ky.append([ten, "Bỏ qua", 0, "chưa có dòng dữ liệu"])
        continue
    bang["ngay"] = pd.to_datetime(bang["ngay"].map(doc_ngay))
    bang["so_tien"] = bang["so_tien"].map(doc_tien)
    for so_dong in bang.index[bang["ngay"].isna() | bang["so_tien"].isna()]:
        loi.append(f"'{ten}' dòng {so_dong + 1}: ngày hoặc tiền không đọc được")

    # 4) Thêm cột tháng, nguồn gốc (sheet, dòng) và cờ ngày lệch tháng
    lech = (bang["ngay"].dt.month != thang) | (bang["ngay"].dt.year != NAM)
    bang = bang.assign(thang=thang, sheet_goc=ten, dong_goc=bang.index + 1,
                       kiem_tra=lech.map({True: "Ngày lệch tháng", False: ""}))
    cac_bang.append(bang)
    ghi_chu = [f"bỏ cột {', '.join(cot_thua)}"] if cot_thua else []
    if lech.any():
        ghi_chu.append(f"{lech.sum()} ngày lệch tháng")
    nhat_ky.append([ten, "Đã gộp", len(bang), "; ".join(ghi_chu)])

# 5) Có lỗi thì dừng, không ghi file kết quả nửa vời
if loi:
    print(f"DỪNG: {len(loi)} lỗi trong {FILE.name}, chưa ghi {KET_QUA}")
    for dong in loi:
        print("  - " + dong)
    print("Cách sửa: xóa hoặc đổi tên sheet thừa, sửa ô hỏng, rồi chạy lại.")
    sys.exit(1)

du_lieu = pd.concat(cac_bang, ignore_index=True)
du_lieu = du_lieu.sort_values(["thang", "dong_goc"], ignore_index=True)
trung = du_lieu[du_lieu["so_phieu"].duplicated(keep=False)]
if len(trung):
    print(f"DỪNG: {len(trung)} dòng trùng số phiếu, chưa ghi {KET_QUA}")
    print(trung[["so_phieu", "sheet_goc", "dong_goc"]].to_string(index=False))
    sys.exit(1)

for ten, ket_qua, so_dong, ghi_chu in nhat_ky:
    print(f"  {repr(ten):<15} {ket_qua:<7} {so_dong:>3} dòng  {ghi_chu}".rstrip())
tong = du_lieu["so_tien"].sum()
so_gop = sum(r[1] == "Đã gộp" for r in nhat_ky)
print(f"Gộp {so_gop}/{len(nhat_ky)} sheet: {len(du_lieu)} phiếu, "
      f"tổng {so_vn(tong)} đ")
for _, r in du_lieu[du_lieu["kiem_tra"] != ""].iterrows():
    print(f"  Cần xem: {r['so_phieu']} ngày {r['ngay']:%d/%m/%Y} "
          f"(sheet '{r['sheet_goc']}', dòng {r['dong_goc']})")
ghi_ket_qua(du_lieu, nhat_ky, KET_QUA)
print(f"Đã ghi {KET_QUA}: sheet 'Dữ liệu chuẩn' và 'Nhật ký gộp'")
