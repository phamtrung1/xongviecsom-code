"""Gộp mọi file Excel bán hàng trong thư mục du_lieu thành 1 báo cáo."""
import sys
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill

from lam_sach import (COT_BAT_BUOC, TEN_COT, doc_chi_nhanh, doc_ngay, doc_so,
                      khoa, so_vn, tim_dong_tieu_de)

THU_MUC = Path("du_lieu")
FILE_BAO_CAO = "bao_cao_tong_hop.xlsx"

# ---------- Bước 1: đọc từng file, tìm dòng tên cột, đổi về tên chuẩn
cac_bang, loi, co_tieu_de_phu = [], [], 0
for duong_dan in sorted(THU_MUC.glob("*.xlsx")):
    if duong_dan.name.startswith("~$"):
        continue                                  # file tạm khi đang mở Excel
    tho = pd.read_excel(duong_dan, header=None)   # đọc thô, chưa có tên cột
    dong = tim_dong_tieu_de(tho)
    if dong is None:
        loi.append(f"{duong_dan.name}: không tìm thấy dòng tên cột")
        continue
    if dong > 0:
        co_tieu_de_phu += 1                       # có dòng thừa phía trên
    bang = tho.iloc[dong + 1:]
    bang.columns = [TEN_COT.get(khoa(o), khoa(o)) for o in tho.iloc[dong]]
    thieu = [cot for cot in COT_BAT_BUOC if cot not in bang.columns]
    if thieu:
        co_san = ", ".join(map(str, tho.iloc[dong].dropna()))
        loi.append(f"{duong_dan.name}: thiếu cột {', '.join(thieu)}\n"
                   f"    Cột đang có: {co_san}")
        continue
    cac_bang.append(bang[COT_BAT_BUOC].assign(file_goc=duong_dan.name))

if loi:  # có file sai mẫu -> dừng hẳn, không ghi báo cáo thiếu dữ liệu
    print("DỪNG LẠI: có file chưa đúng mẫu, chưa ghi báo cáo.")
    for dong_loi in loi:
        print("  *", dong_loi)
    print("Cách sửa: nếu cột chỉ đổi tên, thêm tên mới vào TEN_COT")
    print("(lam_sach.py); nếu thiếu thật, nhờ chi nhánh gửi lại file.")
    sys.exit(1)

du_lieu = pd.concat(cac_bang, ignore_index=True)
print(f"Đọc {len(cac_bang)} file, được {so_vn(len(du_lieu))} dòng "
      f"({co_tieu_de_phu} file có dòng thừa phía trên, đã bỏ qua)")

# ---------- Bước 2: làm sạch
khong_ma = du_lieu["ma_don"].isna()           # dòng trống, dòng "Tổng cộng"
tien_dong_tong = du_lieu.loc[khong_ma, "doanh_thu"].map(doc_so).sum()
du_lieu = du_lieu[~khong_ma].copy()
print(f"Bỏ {khong_ma.sum()} dòng không có mã đơn (dòng trống, dòng tổng)")
print(f"  -> nếu giữ lại, doanh thu bị cộng thừa {so_vn(tien_dong_tong)} đ")

y_het = du_lieu.duplicated(subset=COT_BAT_BUOC).sum()  # trước khi làm sạch

du_lieu["ngay"] = pd.to_datetime(du_lieu["ngay"].map(doc_ngay))
du_lieu["so_luong"] = du_lieu["so_luong"].map(doc_so)
du_lieu["doanh_thu"] = du_lieu["doanh_thu"].map(doc_so)
du_lieu["chi_nhanh"] = du_lieu["chi_nhanh"].map(doc_chi_nhanh)
du_lieu["ma_don"] = du_lieu["ma_don"].astype(str).str.strip().str.upper()

# Làm sạch xong mà ô vẫn trống = gặp giá trị lạ -> dừng cho người kiểm tra
dong_la = du_lieu[du_lieu[COT_BAT_BUOC].isna().any(axis=1)]
if len(dong_la):
    print(dong_la.head().to_string())
    sys.exit(f"Có {len(dong_la)} dòng chứa giá trị lạ (xem ở trên).")

truoc = len(du_lieu)
du_lieu = du_lieu.drop_duplicates(subset="ma_don")   # mỗi mã đơn giữ 1 dòng
print(f"Xóa {truoc - len(du_lieu)} dòng trùng mã đơn "
      f"(chỉ {y_het} dòng trong đó giống y hệt nhau)")
du_lieu = du_lieu.sort_values(["ngay", "ma_don"])
tong = du_lieu["doanh_thu"].sum()
print(f"Còn {so_vn(len(du_lieu))} đơn hàng sạch, doanh thu {so_vn(tong)} đ")

# ---------- Bước 3: tổng hợp theo chi nhánh và theo tháng
theo_cn = (du_lieu.groupby("chi_nhanh")
           .agg(so_don=("ma_don", "count"), doanh_thu=("doanh_thu", "sum"))
           .sort_values("doanh_thu", ascending=False))
theo_cn["ty_trong"] = theo_cn["doanh_thu"] / tong

du_lieu["thang"] = du_lieu["ngay"].dt.strftime("%Y-%m")   # 2026-01, 2026-02
theo_thang = du_lieu.pivot_table(index="thang", columns="chi_nhanh",
                                 values="doanh_thu", aggfunc="sum")
theo_thang = theo_thang[theo_cn.index]       # cột xếp theo doanh thu
theo_thang["Tổng"] = theo_thang.sum(axis=1)

# ---------- Bước 4: ghi ra Excel, định dạng cho dễ đọc
TEN_HIEN_THI = {"ngay": "Ngày", "ma_don": "Mã đơn", "chi_nhanh": "Chi nhánh",
                "san_pham": "Sản phẩm", "so_luong": "Số lượng",
                "doanh_thu": "Doanh thu", "file_goc": "File gốc",
                "thang": "Tháng", "so_don": "Số đơn", "ty_trong": "Tỷ trọng"}
CAC_SHEET = {"Theo chi nhánh": theo_cn.reset_index(),
             "Theo tháng": theo_thang.reset_index(),
             "Dữ liệu sạch": du_lieu}


def do_dai(o):
    """Số ký tự khi hiển thị một ô, dùng để đặt độ rộng cột."""
    if o.is_date:
        return 10                                # 05/01/2026
    if o.data_type == "n":
        return len(f"{o.value:,.0f}")            # 1.250.000
    return len(str(o.value))


def dinh_dang(ws):
    """Tiêu đề đậm có nền màu, cố định dòng đầu, định dạng số, độ rộng cột."""
    ws.freeze_panes = "A2"                       # cuộn xuống vẫn thấy tiêu đề
    ws.auto_filter.ref = ws.dimensions           # nút lọc ở dòng tiêu đề
    for o in ws[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor="1E6B52")
    for cot in ws.columns:
        for o in cot[1:]:
            if o.is_date:
                o.number_format = "dd/mm/yyyy"
            elif o.data_type == "n":             # "n" = ô chứa số
                o.number_format = ("0.0%" if cot[0].value == "Tỷ trọng"
                                   else "#,##0")
        rong = max(do_dai(o) for o in cot) + 4
        ws.column_dimensions[cot[0].column_letter].width = rong


with pd.ExcelWriter(FILE_BAO_CAO, engine="openpyxl") as excel:
    for ten_sheet, bang in CAC_SHEET.items():
        bang = bang.rename(columns=TEN_HIEN_THI)
        bang.to_excel(excel, sheet_name=ten_sheet, index=False)
        dinh_dang(excel.sheets[ten_sheet])

print("\nDoanh thu theo chi nhánh:")
for cn in theo_cn.itertuples():
    ty_trong = f"{cn.ty_trong:.1%}".replace(".", ",")
    print(f"  {cn.Index:<8} {cn.so_don:>4} đơn {so_vn(cn.doanh_thu):>13} đ"
          f"  {ty_trong:>6}")
print(f"Đã ghi {FILE_BAO_CAO}, gồm {len(CAC_SHEET)} sheet:")
print("  " + " | ".join(CAC_SHEET))
