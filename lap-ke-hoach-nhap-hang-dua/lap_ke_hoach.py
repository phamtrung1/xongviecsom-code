"""Lập kế hoạch nhập hàng: đọc đơn hàng + tồn kho, ghi file Excel kế hoạch."""
import sys

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import quy_dinh as q
from ke_hoach import (doc_don_hang, doc_san_pham, so_vn, thap_phan,
                      toc_do_ban, tinh_mot_san_pham)

don, th = doc_don_hang("don_hang.csv")
sp, loi = doc_san_pham("san_pham.csv")
if loi:
    print("DỪNG: bảng sản phẩm có lỗi, chưa lập kế hoạch.")
    for dong_loi in loi:
        print("  -", dong_loi)
    print("Sửa san_pham.csv rồi chạy lại.")
    sys.exit(1)

het = pd.read_csv("het_hang.csv", dtype=str)
het["Mã SP"] = het["Mã SP"].str.strip().str.upper()
het["Ngày"] = pd.to_datetime(het["Ngày"], format="%d/%m/%Y")
ma_la = set(don["Mã SP"]) - set(sp["Mã SP"])
if ma_la:
    print(f"DỪNG: đơn hàng có mã không có trong bảng sản phẩm: {ma_la}")
    sys.exit(1)

print(f"Đọc {so_vn(th['tong'])} dòng đơn: bỏ {th['huy']} đơn hủy, "
      f"sửa {th['ma_sua']} mã gõ lệch.")
print(f"Ngày chốt {q.NGAY_CHOT:%d/%m/%Y}, tính tốc độ bán trên "
      f"{q.SO_NGAY_TINH} ngày gần nhất.")

dong_kq = []
so_bao_nhu_nham = 0
for _, r in sp.iterrows():
    ma = r["Mã SP"]
    ngay_het = het.loc[het["Mã SP"] == ma, "Ngày"]
    td, so_ngay, _ = toc_do_ban(don, ma, q.NGAY_CHOT, het_hang=ngay_het,
                                loai_tru=q.NGAY_LOAI_TRU)
    kq = tinh_mot_san_pham(r["Tồn kho"], r["Đang về"], r["Giao hàng (ngày)"],
                           r["Lô nhập"], td, q.NGAY_CHOT)
    kq_quen = tinh_mot_san_pham(r["Tồn kho"], r["Đang về"],
                                r["Giao hàng (ngày)"], r["Lô nhập"], td,
                                q.NGAY_CHOT, tinh_dang_ve=False)
    so_bao_nhu_nham += (kq_quen["trang_thai"] == "Đặt ngay"
                        and kq["trang_thai"] != "Đặt ngay")
    dong_kq.append({
        "Mã SP": ma, "Sản phẩm": r["Tên sản phẩm"], "Tồn kho": int(r["Tồn kho"]),
        "Đang về": int(r["Đang về"]), "Bán/ngày": round(td, 1),
        "Còn bán (ngày)": round(kq["con_ban"], 1),
        "Giao hàng (ngày)": int(r["Giao hàng (ngày)"]),
        "Đặt muộn nhất": kq["han_dat"], "Trễ (ngày)": kq["tre"],
        "Trạng thái": kq["trang_thai"], "SL cần đặt": kq["sl_dat"],
        "Giá vốn": int(r["Giá vốn"]),
        "Tiền nhập": kq["sl_dat"] * int(r["Giá vốn"]),
    })

kh = pd.DataFrame(dong_kq).sort_values("Còn bán (ngày)").reset_index(drop=True)
dem = kh["Trạng thái"].value_counts()
print("Phân loại: " + ", ".join(
    f"{t} {dem.get(t, 0)}" for t in
    ["Đặt ngay", "Sắp tới hạn", "Ổn", "Tồn nhiều"]))
print("Cần đặt ngay (xếp theo số ngày còn bán):")
can_dat = kh[kh["Trạng thái"] == "Đặt ngay"]
for _, r in can_dat.iterrows():
    print(f"  {r['Mã SP']} {r['Sản phẩm']:<21} còn "
          f"{thap_phan(r['Còn bán (ngày)']):>4} ngày, trễ {r['Trễ (ngày)']} "
          f"ngày, đặt {r['SL cần đặt']:>3}")
print(f"Tổng tiền nhập: {so_vn(can_dat['Tiền nhập'].sum())} đ "
      f"cho {len(can_dat)} mặt hàng.")
print(f"Nếu quên hàng đang về, báo nhầm thêm {so_bao_nhu_nham} mặt hàng.")

# ---- ghi file Excel 3 sheet
cot_dat = ["Mã SP", "Sản phẩm", "Bán/ngày", "Còn bán (ngày)", "Trễ (ngày)",
           "SL cần đặt", "Giá vốn", "Tiền nhập"]
gia_dinh = pd.DataFrame([
    ["Ngày chốt số liệu", q.NGAY_CHOT.strftime("%d/%m/%Y")],
    ["Số ngày tính tốc độ bán", q.SO_NGAY_TINH],
    ["Ngày bán dự phòng", q.NGAY_DU_PHONG],
    ["Mỗi lần nhập đủ bán thêm (ngày)", q.NGAY_PHU_THEM],
    ["Báo sắp tới hạn khi còn dưới hạn (ngày)", q.NGAY_CANH_BAO_THEM],
    ["Ngày loại trừ (khuyến mãi)",
     ", ".join(d.strftime("%d/%m/%Y") for d in q.NGAY_LOAI_TRU)],
], columns=["Tham số", "Giá trị"])

TO = {"Đặt ngay": "F8D7D3", "Sắp tới hạn": "FCEFC7", "Tồn nhiều": "DCE6F5"}


def dinh_dang(ws, cot_so, cot_ngay=(), cot_trang_thai=None):
    """Tiêu đề đậm có nền, cố định dòng đầu, nút lọc, số có dấu phân cách."""
    for o in ws[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor="1E6B52")
        o.alignment = Alignment(horizontal="center", vertical="center",
                                wrap_text=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    tieu_de = [o.value for o in ws[1]]
    for ten in cot_so:
        j = tieu_de.index(ten) + 1
        for o in ws.iter_rows(min_row=2, min_col=j, max_col=j):
            o[0].number_format = "#,##0.0" if ten in ("Bán/ngày",
                                                      "Còn bán (ngày)") else "#,##0"
    for ten in cot_ngay:
        j = tieu_de.index(ten) + 1
        for o in ws.iter_rows(min_row=2, min_col=j, max_col=j):
            o[0].number_format = "dd/mm/yyyy"
    if cot_trang_thai:
        j = tieu_de.index(cot_trang_thai) + 1
        for hang in ws.iter_rows(min_row=2):
            mau = TO.get(hang[j - 1].value)
            if mau:
                hang[j - 1].fill = PatternFill("solid", fgColor=mau)
    for j, cot in enumerate(ws.columns, 1):
        rong = max(len(str(o.value)) if o.value is not None else 0
                   for o in cot)
        ws.column_dimensions[get_column_letter(j)].width = min(rong + 4, 42)


with pd.ExcelWriter("ke_hoach_nhap_hang.xlsx", engine="openpyxl") as ghi:
    can_dat[cot_dat].to_excel(ghi, sheet_name="Cần đặt ngay", index=False)
    kh.to_excel(ghi, sheet_name="Tất cả sản phẩm", index=False)
    gia_dinh.to_excel(ghi, sheet_name="Giả định", index=False)
    so_cot = ["Tồn kho", "Đang về", "Bán/ngày", "Còn bán (ngày)", "Trễ (ngày)",
              "SL cần đặt", "Giá vốn", "Tiền nhập", "Giao hàng (ngày)"]
    dinh_dang(ghi.sheets["Cần đặt ngay"], [c for c in so_cot if c in cot_dat])
    dinh_dang(ghi.sheets["Tất cả sản phẩm"], so_cot, ["Đặt muộn nhất"],
              "Trạng thái")
    dinh_dang(ghi.sheets["Giả định"], [])
print("Đã ghi ke_hoach_nhap_hang.xlsx: 3 sheet "
      "(Cần đặt ngay, Tất cả sản phẩm, Giả định).")
