"""Đối chiếu sao kê ngân hàng với sổ chi tiết 112, tìm giao dịch lệch."""
import json
from itertools import combinations

import pandas as pd

from doc_du_lieu import doc_sao_ke, doc_so_chi_tiet, vn

CUA_SO = pd.Timedelta(days=3)       # ngân hàng ghi trễ tối đa 3 ngày
NGUONG = 0.1                        # lệch tối đa 10%: nghi gõ sai số
TU_KHOA_PHI = ("PHI ", "LAI ")      # dấu hiệu phí, lãi trên sao kê
nh, so = doc_sao_ke(), doc_so_chi_tiet()
for df in (nh, so):
    df["loai"], df["cap"] = "", ""


def danh_dau(df, idx, loai, cap):
    df.loc[idx, "loai"], df.loc[idx, "cap"] = loai, cap


# Bước 1: khớp một - một: cùng số tiền, ngày gần nhất trong cửa sổ
for i, a in nh.iterrows():
    ung = so[(so.loai == "") & (so.so_tien == a.so_tien)
             & ((so.ngay - a.ngay).abs() <= CUA_SO)]
    if len(ung):
        j = (ung.ngay - a.ngay).abs().idxmin()
        danh_dau(nh, i, "Khớp", so.ma[j])
        danh_dau(so, j, "Khớp", a.ma)
buoc1 = (nh.loai == "Khớp").sum()


# Bước 2: một dòng bên này bằng tổng hai dòng bên kia (chuyển tách)
def khop_tach(mot, hai):
    for i, a in mot[mot.loai == ""].iterrows():
        con = hai[(hai.loai == "") & ((hai.ngay - a.ngay).abs() <= CUA_SO)]
        for j, k in combinations(con.index, 2):
            if con.so_tien[j] + con.so_tien[k] == a.so_tien:
                danh_dau(mot, i, "Khớp tách 2 lần", f"{hai.ma[j]}+{hai.ma[k]}")
                danh_dau(hai, [j, k], "Khớp tách 2 lần", a.ma)
                break


khop_tach(so, nh)
khop_tach(nh, so)

# Bước 3: gọi tên từng dòng còn lệch
for i, a in nh[nh.loai == ""].iterrows():
    if a.dien_giai.startswith(TU_KHOA_PHI):
        danh_dau(nh, i, "Phí, lãi ngân hàng", "")
for i, a in so[so.loai == ""].iterrows():
    trung = so[(so.index != i) & (so.so_tien == a.so_tien)
               & (so.ngay == a.ngay) & (so.dien_giai == a.dien_giai)]
    if len(trung):
        danh_dau(so, i, "Nghi nhập trùng", trung.ma.iloc[0])
for i, a in so[so.loai == ""].iterrows():
    for j, b in nh[nh.loai == ""].iterrows():
        gan = abs(a.ngay - b.ngay) <= CUA_SO
        if gan and a.so_tien * b.so_tien > 0 and \
                abs(a.so_tien - b.so_tien) <= abs(b.so_tien) * NGUONG:
            danh_dau(so, i, "Nghi gõ sai số tiền", b.ma)
            danh_dau(nh, j, "Nghi gõ sai số tiền", a.ma)
            break
so.loc[so.loai == "", "loai"] = "Sổ có, ngân hàng chưa có"
nh.loc[nh.loai == "", "loai"] = "Ngân hàng có, sổ chưa có"

# Bước 4: kiểm tra chéo bằng số dư cuối kỳ
lech_nh = nh[~nh.loai.str.startswith("Khớp")]
lech_so = so[~so.loai.str.startswith("Khớp")]
chenh = nh.so_du.iloc[-1] - so.so_du.iloc[-1]
giai_thich = lech_nh.so_tien.sum() - lech_so.so_tien.sum()

print(f"Sao kê {len(nh)} dòng | Sổ chi tiết {len(so)} dòng")
print(f"Cửa sổ ngày: {CUA_SO.days} | ngưỡng nghi gõ sai: {NGUONG:.0%}")
print(f"Bước 1 khớp một - một : {buoc1} cặp")
for _, a in so[so.loai == "Khớp tách 2 lần"].iterrows():
    hai = nh[nh.loai.eq("Khớp tách 2 lần") & nh.cap.eq(a.ma)].so_tien
    print(f"Bước 2 khớp tách 2 lần: {vn(a.so_tien)} = "
          + " + ".join(vn(x) for x in hai))
bang = pd.concat([lech_nh.assign(ben="Sao kê"), lech_so.assign(ben="Sổ")])
print(f"Còn lệch {len(bang)} dòng: {len(lech_nh)} dòng sao kê, "
      f"{len(lech_so)} dòng sổ")
bang["anh_huong"] = bang.so_tien.where(bang.ben == "Sao kê", -bang.so_tien)
for loai, g in bang.groupby("loai", sort=False):
    x = g.anh_huong.sum()
    print(f"  {loai:<25}: {len(g)} dòng | {'+' if x > 0 else ''}{vn(x)}")
print(f"Chênh lệch số dư: {vn(chenh)} | các dòng lệch giải thích: "
      f"{vn(giai_thich)}")
print(f"Còn lại chưa giải thích: {vn(chenh - giai_thich)} đồng")

# Xuất kết quả: file Excel đầy đủ, danh sách lệch, số liệu cho biểu đồ
with pd.ExcelWriter("ket_qua_doi_chieu.xlsx") as xl:
    for ten, df in (("Sao kê", nh), ("Sổ chi tiết", so)):
        df.assign(ngay=df.ngay.dt.strftime("%d/%m/%Y")).to_excel(
            xl, sheet_name=ten, index=False)
bang.assign(ngay=bang.ngay.dt.strftime("%d/%m/%Y"),
            so_tien=bang.so_tien.map(vn))[
    ["ben", "ngay", "so_tien", "loai"]].set_axis(
    ["Bên", "Ngày", "Số tiền", "Loại lệch"], axis=1).to_csv(
    "chenh_lech.csv", index=False)
chinh_xac = nh.merge(so, on=["ngay", "so_tien"], how="outer",
                     indicator=True)._merge.ne("both").sum()
json.dump([{"label": "Khớp chính xác", "value": int(chinh_xac)},
           {"label": "Cửa sổ 3 ngày", "value": int(len(nh) + len(so) - 2 * buoc1)},
           {"label": "Thêm khớp tách", "value": len(bang)}],
          open("tien_do.json", "w", encoding="utf-8"), ensure_ascii=False)
