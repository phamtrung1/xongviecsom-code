"""Tổng hợp mọi file hóa đơn XML trong thư mục du_lieu thành 1 bảng kê."""
import sys
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill

from hoa_don import doc_hoa_don, so_vn

THU_MUC = Path("du_lieu")
FILE_BAO_CAO = "bang_ke_dau_vao.xlsx"
KHOA = ["ky_hieu", "so_hd", "mst_ban"]        # một hóa đơn = ký hiệu + số + MST bán

# ---------- Bước 1: đọc từng file, gom lỗi thay vì dừng ở file đầu tiên
cac_hd, cac_dong, loi = [], [], []
for duong_dan in sorted(THU_MUC.glob("*.xml")):
    try:
        hd, dong = doc_hoa_don(duong_dan)
    except ValueError as e:
        loi.append(f"{duong_dan.name}: {e}")
        continue
    cac_hd.append(hd)
    cac_dong.extend(dong)

if loi:  # có file hỏng -> dừng hẳn, không ghi bảng kê thiếu hóa đơn
    print("DỪNG LẠI: có file chưa đọc được, chưa ghi bảng kê.")
    for dong_loi in loi:
        print("  *", dong_loi)
    print("Cách sửa: tải lại file từ nơi xuất hóa đơn, rồi chạy lại.")
    sys.exit(1)

bang = pd.DataFrame(cac_hd)
print(f"Đọc {len(bang)} file XML, {so_vn(len(cac_dong))} dòng hàng")

# ---------- Bước 2: loại hóa đơn trùng (cùng ký hiệu, số, MST người bán)
trung = bang.duplicated(KHOA, keep="first")
giu = bang[~trung].set_index(KHOA)
ghi_chu_them, khac_tien = {}, 0
for _, r in bang[trung].iterrows():
    khoa = (r["ky_hieu"], r["so_hd"], r["mst_ban"])
    if giu.loc[khoa, "tong"] != r["tong"]:
        khac_tien += 1
        ghi_chu_them[khoa] = f"Có bản trùng khác tiền ({r['file_goc']})"
print(f"Trùng: {trung.sum()} file, trong đó {trung.sum() - khac_tien} "
      f"giống y hệt, {khac_tien} khác số tiền")
bang = bang[~trung].copy()
dong = pd.DataFrame(cac_dong)
dong = dong[dong["file_goc"].isin(bang["file_goc"])]
print(f"Còn {len(bang)} hóa đơn duy nhất, {so_vn(len(dong))} dòng hàng")

# ---------- Bước 3: ghép ghi chú kiểm tra, đánh dấu hóa đơn cần xem lại


def gop_ghi_chu(r):
    khoa = (r["ky_hieu"], r["so_hd"], r["mst_ban"])
    cac_ghi_chu = list(r["ghi_chu"])
    if khoa in ghi_chu_them:
        cac_ghi_chu.append(ghi_chu_them[khoa])
    return "; ".join(cac_ghi_chu)


bang["ghi_chu"] = bang.apply(gop_ghi_chu, axis=1)
bang["trang_thai"] = bang["ghi_chu"].map(lambda g: "Cần kiểm tra" if g else "Đạt")
bang = bang.sort_values(["ngay", "ky_hieu", "so_hd"]).reset_index(drop=True)
can_xem = bang[bang["trang_thai"] != "Đạt"]
print(f"Cần kiểm tra: {len(can_xem)} hóa đơn")
for _, r in can_xem.iterrows():
    print(f"  {r['ky_hieu']} {r['so_hd']}: {r['ghi_chu'][:56]}")

# ---------- Bước 4: các bảng tổng hợp
bang_ke = bang.rename(columns={
    "ngay": "Ngày lập", "ky_hieu": "Ký hiệu", "so_hd": "Số HĐ",
    "mst_ban": "MST người bán", "ten_ban": "Người bán",
    "chua_thue": "Tiền chưa thuế", "tien_thue": "Tiền thuế",
    "tong": "Tổng thanh toán", "trang_thai": "Trạng thái",
    "ghi_chu": "Ghi chú", "file_goc": "File gốc"})[
    ["Ngày lập", "Ký hiệu", "Số HĐ", "MST người bán", "Người bán",
     "Tiền chưa thuế", "Tiền thuế", "Tổng thanh toán", "Trạng thái",
     "Ghi chú", "File gốc"]]

theo_thue = (dong.groupby("thue_suat")
             .agg(so_dong=("thanh_tien", "size"),
                  chua_thue=("thanh_tien", "sum"),
                  tien_thue=("tien_thue", "sum"))
             .reset_index().sort_values("thue_suat"))
theo_thue["thue_suat"] = theo_thue["thue_suat"].map(lambda t: f"{t}%")
theo_thue.columns = ["Thuế suất", "Số dòng", "Tiền chưa thuế", "Tiền thuế"]

theo_ncc = (bang.groupby(["mst_ban", "ten_ban"])
            .agg(so_hd=("so_hd", "size"), chua_thue=("chua_thue", "sum"),
                 tien_thue=("tien_thue", "sum"), tong=("tong", "sum"))
            .reset_index().sort_values("tong", ascending=False))
theo_ncc.columns = ["MST", "Nhà cung cấp", "Số HĐ", "Tiền chưa thuế",
                    "Tiền thuế", "Tổng thanh toán"]

# ---------- Bước 5: ghi Excel, MST và số HĐ giữ dạng chữ
CAC_BANG = {"Bảng kê": bang_ke, "Theo thuế suất": theo_thue,
            "Theo nhà cung cấp": theo_ncc, "Cần kiểm tra": bang_ke.loc[can_xem.index]}
SO_TIEN = {"Tiền chưa thuế", "Tiền thuế", "Tổng thanh toán"}


def dinh_dang(sheet, bang_sheet):
    for o in sheet[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor="1E6B52")
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for i, ten in enumerate(bang_sheet.columns, start=1):
        cot = sheet.cell(row=1, column=i).column_letter
        sheet.column_dimensions[cot].width = min(
            max(len(str(ten)), *(len(str(v)) for v in bang_sheet[ten])) + 3, 46)
        for o in sheet[cot][1:]:
            if ten in SO_TIEN:
                o.number_format = "#,##0"
            elif ten == "Ngày lập":
                o.number_format = "dd/mm/yyyy"


with pd.ExcelWriter(FILE_BAO_CAO, engine="openpyxl") as ghi:
    for ten, b in CAC_BANG.items():
        b.to_excel(ghi, sheet_name=ten, index=False)
        dinh_dang(ghi.sheets[ten], b)

print(f"Đã ghi {FILE_BAO_CAO}: {len(CAC_BANG)} sheet")
print("--- Tổng hợp theo thuế suất (đ) ---")
for _, r in theo_thue.iterrows():
    print(f"  {r['Thuế suất']:>4} {r['Số dòng']:>4} dòng  "
          f"chưa thuế {so_vn(r['Tiền chưa thuế']):>14}  "
          f"thuế {so_vn(r['Tiền thuế']):>12}")
print("--- Tổng ---")
print(f"Tiền chưa thuế : {so_vn(bang['chua_thue'].sum())} đ")
print(f"Tiền thuế      : {so_vn(bang['tien_thue'].sum())} đ")
print(f"Tổng thanh toán: {so_vn(bang['tong'].sum())} đ")
dat = bang[bang["trang_thai"] == "Đạt"]
print(f"Riêng {len(dat)} hóa đơn Đạt: tiền thuế {so_vn(dat['tien_thue'].sum())} đ")
