"""Tách ô chứa nhiều mã hàng thành nhiều dòng: mỗi mã hàng một dòng.

Cách chạy: python tach_dong.py [đường_dẫn_file_đơn_hàng.xlsx]
Kết quả: don_hang_tach_dong.xlsx gồm 3 sheet.
"""
import sys

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

from tach import so_vn, tach_ma, tach_so_luong

FILE = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/don_hang_T11_2026.xlsx"
COT_CAN = ["Ngày", "Mã đơn", "Khách hàng", "Nhân viên bán", "Mã hàng",
           "Số lượng"]

# 1) Đọc file, kiểm tra đủ cột
don = pd.read_excel(FILE, sheet_name="Đơn hàng")
thieu = [c for c in COT_CAN if c not in don.columns]
if thieu:
    print(f"LỖI: {FILE} thiếu cột {', '.join(thieu)}. Dừng lại.")
    sys.exit(1)
danh_muc = pd.read_excel("du_lieu/danh_muc_hang.xlsx")
print(f"Đọc {FILE}: {len(don)} dòng (mỗi đơn 1 dòng)")

# 2) Tách mỗi ô thành một danh sách, rồi đếm số phần tử
don["ds_ma"] = don["Mã hàng"].map(tach_ma)
don["ds_sl"] = don["Số lượng"].map(tach_so_luong)
so_ma = don["ds_ma"].map(len)
so_sl = don["ds_sl"].map(lambda l: -1 if l is None else len(l))
huy = so_ma == 0
lech = ~huy & (so_ma != so_sl)
print(f"  Bỏ {huy.sum()} đơn đã hủy (ô Mã hàng trống)")
print(f"  {lech.sum()} đơn có số mã khác số số lượng -> sheet Cần kiểm tra")

kiem_tra = [{"Mã đơn": r["Mã đơn"], "Mã hàng (ô gốc)": r["Mã hàng"],
             "Số lượng (ô gốc)": r["Số lượng"],
             "Vấn đề": f"{len(r['ds_ma'])} mã nhưng "
                       + ("số lượng không phải số" if r["ds_sl"] is None
                          else f"{len(r['ds_sl'])} số lượng")}
            for _, r in don[lech].iterrows()]

# 3) Tách thành dòng: hai cột danh sách được "nổ" ra CÙNG LÚC
hop_le = don[~huy & ~lech]
dong = (hop_le.drop(columns=["Mã hàng", "Số lượng"])
        .rename(columns={"ds_ma": "Mã hàng", "ds_sl": "Số lượng"})
        .explode(["Mã hàng", "Số lượng"], ignore_index=True))
dong["Số lượng"] = dong["Số lượng"].astype(int)
dong.insert(4, "Dòng", dong.groupby("Mã đơn").cumcount() + 1)
print(f"Tách {len(hop_le)} đơn hợp lệ thành {so_vn(len(dong))} dòng hàng"
      " (mỗi mã 1 dòng)")
sl_truoc = hop_le["ds_sl"].map(sum).sum()

# 4) Ghép tên hàng, đơn giá từ danh mục; mã lạ đưa sang Cần kiểm tra
dong = dong.merge(danh_muc, on="Mã hàng", how="left", validate="many_to_one")
la = dong["Tên hàng"].isna()
kiem_tra += [{"Mã đơn": r["Mã đơn"], "Mã hàng (ô gốc)": r["Mã hàng"],
              "Số lượng (ô gốc)": r["Số lượng"],
              "Vấn đề": "Mã không có trong danh mục"}
             for _, r in dong[la].iterrows()]
sl_sau = dong["Số lượng"].sum()
dong = dong[~la].copy()
dong["Thành tiền"] = dong["Số lượng"] * dong["Đơn giá"]
dong = dong[["Ngày", "Mã đơn", "Khách hàng", "Nhân viên bán", "Dòng",
             "Mã hàng", "Tên hàng", "Đơn vị", "Số lượng", "Đơn giá",
             "Thành tiền"]]
print(f"  {la.sum()} dòng có mã không có trong danh mục -> sheet Cần kiểm tra")
print(f"  Còn {so_vn(len(dong))} dòng hàng ghép được tên hàng và đơn giá")
khop = "khớp" if sl_truoc == sl_sau else "LỆCH, cần kiểm tra"
print(f"Kiểm tra: tổng số lượng trước tách {so_vn(sl_truoc)},"
      f" sau tách {so_vn(sl_sau)} -> {khop}")
print(f"Doanh thu các dòng hợp lệ: {so_vn(dong['Thành tiền'].sum())} đ")

# 5) Tổng hợp theo mã hàng: việc không làm được khi còn nhiều mã trong 1 ô
theo_ma = (dong.groupby(["Mã hàng", "Tên hàng", "Đơn vị"], as_index=False)
           .agg(**{"Số đơn": ("Mã đơn", "nunique"),
                   "Số lượng": ("Số lượng", "sum"),
                   "Thành tiền": ("Thành tiền", "sum")})
           .sort_values(["Số đơn", "Thành tiền"], ascending=False))
print("5 mã hàng xuất hiện trong nhiều đơn nhất:")
for _, r in theo_ma.head(5).iterrows():
    print(f"  {r['Mã hàng']}  {r['Tên hàng']:<26} {r['Số đơn']:>3} đơn"
          f" {r['Số lượng']:>5} {r['Đơn vị']}")

# 6) Ghi file Excel 3 sheet, có định dạng
kiem_tra = pd.DataFrame(kiem_tra)
kiem_tra["Xác nhận"] = ""
SHEET = {"Từng dòng hàng": dong, "Theo mã hàng": theo_ma,
         "Cần kiểm tra": kiem_tra}
with pd.ExcelWriter("don_hang_tach_dong.xlsx", engine="openpyxl") as ghi:
    for ten, bang in SHEET.items():
        bang.to_excel(ghi, sheet_name=ten, index=False)
        ws = ghi.sheets[ten]
        for o in ws[1]:
            o.font = Font(bold=True, color="FFFFFF")
            o.fill = PatternFill("solid", fgColor="1E6B52")
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cot in ws.columns:
            ten_cot = cot[0].value
            rong = max(len(str(o.value or "")) for o in cot)
            ws.column_dimensions[cot[0].column_letter].width = min(rong + 3, 40)
            for o in cot[1:]:
                if ten_cot in ("Đơn giá", "Thành tiền", "Số lượng"):
                    o.number_format = "#,##0"
                elif ten_cot == "Ngày":
                    o.number_format = "DD/MM/YYYY"
                elif "ô gốc" in str(ten_cot):
                    o.alignment = Alignment(wrap_text=True)
print("Đã ghi don_hang_tach_dong.xlsx:")
for ten, bang in SHEET.items():
    print(f"  sheet {ten:<15} {so_vn(len(bang)):>5} dòng")
