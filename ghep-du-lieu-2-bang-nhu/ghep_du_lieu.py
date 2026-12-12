"""Ghép sổ xuất kho với danh mục hàng hóa, giống VLOOKUP nhưng không có #N/A
âm thầm: chuẩn hóa mã, xử lý mã trùng, ghép trái, liệt kê dòng không khớp."""
import argparse
import sys

import pandas as pd

from xuat_excel import ghi_excel

KHOA = "Mã hàng"
DO_DAI_MA = 5                                   # mã chuẩn: 5 chữ số, vd 01003
vn = lambda so: f"{so:,.0f}".replace(",", ".")  # 1234567 -> 1.234.567


def doc_bang(duong_dan, cot_can_co):
    bang = pd.read_excel(duong_dan, dtype={KHOA: str})  # mã luôn là chữ
    thieu = [c for c in cot_can_co if c not in bang.columns]
    if thieu:
        sys.exit(f"LỖI: {duong_dan} thiếu cột {thieu}")
    bang["Mã gốc"] = bang[KHOA].fillna("")
    return bang


def chuan_hoa_ma(ma):
    ma = ma.replace("\xa0", " ").strip()        # bỏ dấu cách thừa
    if ma.isdigit() and len(ma) < DO_DAI_MA:     # 1003 -> 01003
        ma = ma.zfill(DO_DAI_MA)
    return ma


def ly_do_sua(goc, moi):
    if goc == moi:
        return ""
    return "Dấu cách thừa" if goc != goc.strip() else "Mất số 0 đầu"


def chon_gia_moi_nhat(dm):
    dm = dm.sort_values([KHOA, "Ngày áp dụng"])
    trung = dm[dm.duplicated(KHOA, keep=False)].copy()
    cung_ngay = trung[trung.duplicated([KHOA, "Ngày áp dụng"], keep=False)]
    if len(cung_ngay):
        print("LỖI: danh mục có mã trùng mà cùng ngày áp dụng,")
        print("không biết dùng giá nào. Sửa danh mục rồi chạy lại:")
        for _, r in cung_ngay.iterrows():
            print(f"  {r[KHOA]}  {r['Ngày áp dụng']:%d/%m/%Y}  "
                  f"{vn(r['Đơn giá'])} đồng")
        sys.exit(1)
    moi_nhat = dm.drop_duplicates(KHOA, keep="last")
    trung["Dòng được dùng"] = trung.index.isin(moi_nhat.index)
    return moi_nhat, trung


def goi_y(ma, ma_hop_le):
    thu = ma.upper().replace("O", "0")          # chữ O gõ nhầm thay số 0
    if thu != ma and thu in ma_hop_le:
        return f"Có thể là {thu} (gõ chữ O thay số 0)"
    return "Chưa có trong danh mục"


ap = argparse.ArgumentParser()
ap.add_argument("--danh-muc", default="du_lieu/danh_muc_hang_hoa.xlsx")
ap.add_argument("--xuat-kho", default="du_lieu/xuat_kho_T11_2026.xlsx")
a = ap.parse_args()
dm = doc_bang(a.danh_muc, [KHOA, "Tên hàng", "Đơn giá", "Ngày áp dụng"])
xk = doc_bang(a.xuat_kho, ["Số phiếu", KHOA, "Số lượng"])
print(f"Đọc danh mục: {len(dm)} dòng · xuất kho: {len(xk)} dòng")

# 1) Chuẩn hóa khóa ở CẢ HAI bảng, ghi lại ô nào đã sửa và vì sao
for bang in (dm, xk):
    bang[KHOA] = bang["Mã gốc"].map(chuan_hoa_ma)
xk["Lý do sửa"] = [ly_do_sua(g, m) for g, m in zip(xk["Mã gốc"], xk[KHOA])]
da_sua = xk[xk["Lý do sửa"] != ""]
dem = da_sua["Lý do sửa"].value_counts()
print(f"Chuẩn hóa Mã hàng: sửa {len(da_sua)} ô ("
      + ", ".join(f"{n} {ly_do.lower()}" for ly_do, n in dem.items()) + ")")

# 2) Danh mục có mã trùng: giữ dòng có ngày áp dụng mới nhất
dm1, trung = chon_gia_moi_nhat(dm)
print(f"Danh mục: {trung[KHOA].nunique()} mã có nhiều dòng giá"
      f" -> giữ dòng mới nhất, còn {len(dm1)} mã")

# 3) Ghép trái: giữ mọi dòng xuất kho, mỗi dòng khớp tối đa 1 mã
cot_lay = [KHOA, "Tên hàng", "Nhóm hàng", "ĐVT", "Đơn giá"]
kq = xk.merge(dm1[cot_lay], on=KHOA, how="left",
              validate="many_to_one", indicator="Tình trạng")
assert len(kq) == len(xk), "Số dòng thay đổi sau khi ghép!"
kq["Tình trạng"] = kq["Tình trạng"].astype(str).map(
    {"both": "Đã ghép", "left_only": "Không tìm thấy"})
kq["Thành tiền"] = kq["Số lượng"] * kq["Đơn giá"]
print(f"Ghép trái: {len(xk)} dòng vào, {len(kq)} dòng ra")
for tt, n in kq["Tình trạng"].value_counts().items():
    print(f"  {tt:<15}: {n} dòng")

# 4) Dòng không tìm thấy: gom theo mã, kèm gợi ý, KHÔNG tự sửa
ko = kq[kq["Tình trạng"] == "Không tìm thấy"]
ko_thay = (ko.groupby("Mã gốc", sort=False)
             .agg(**{"Số dòng": (KHOA, "size"),
                     "Tổng số lượng": ("Số lượng", "sum"),
                     "Phiếu đầu tiên": ("Số phiếu", "first")})
             .reset_index().rename(columns={"Mã gốc": KHOA}))
ko_thay["Gợi ý"] = ko_thay[KHOA].map(lambda m: goi_y(m, set(dm1[KHOA])))
print(f"Không tìm thấy: {len(ko_thay)} mã, {len(ko)} dòng"
      " -> sheet Không tìm thấy")
for _, r in ko_thay.iterrows():
    print(f"  {r[KHOA]}: {r['Số dòng']} dòng · {r['Gợi ý']}")

# 5) Kiểm tra tiền: giá mới nhất so với kiểu VLOOKUP lấy dòng đầu tiên
dau_tien = dm.drop_duplicates(KHOA, keep="first").set_index(KHOA)
tien_cu = (kq["Số lượng"] * kq[KHOA].map(dau_tien["Đơn giá"])).sum()
tong = kq["Thành tiền"].sum()
print(f"Tổng thành tiền (dòng đã ghép): {vn(tong)} đồng")
print(f"Nếu lấy dòng đầu như VLOOKUP  : {vn(tien_cu)} đồng"
      f" (thấp hơn {vn(tong - tien_cu)})")

# 6) Ghi file Excel
cot_kq = ["Số phiếu", "Ngày xuất", "Cửa hàng", KHOA, "Tên hàng", "ĐVT",
          "Số lượng", "Đơn giá", "Thành tiền", "Tình trạng"]
ghi_excel("ket_qua_ghep.xlsx", {
    "Kết quả ghép": kq[cot_kq],
    "Không tìm thấy": ko_thay,
    "Mã đã sửa": da_sua[["Số phiếu", "Mã gốc", KHOA, "Lý do sửa"]],
    "Mã trùng danh mục": trung[[KHOA, "Tên hàng", "Đơn giá", "Ngày áp dụng",
                                "Dòng được dùng"]],
})
print("Đã ghi ket_qua_ghep.xlsx (4 sheet)")
