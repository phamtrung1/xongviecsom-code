"""So sánh kế hoạch và thực hiện ngân sách theo phòng ban, tô màu vượt chi.

Chạy:  python so_sanh.py  [sổ chi .csv]
"""
import sys
import unicodedata

import pandas as pd

import quy_dinh as qd
from dinh_dang import co_dau, phan_tram, so, trieu
from xuat_excel import ghi_excel

KE_HOACH = "du_lieu/ke_hoach_2026.csv"
SO_CHI = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/thuc_hien_2026.csv"
KET_QUA = "so_sanh_ngan_sach_T9_2026.xlsx"
KHOA = ["phong", "muc"]


def khoa(ten):                   # " kinh  doanh " -> "kinh doanh" để so khớp
    return " ".join(unicodedata.normalize("NFC", str(ten)).split()).casefold()


def doc_csv(duong_dan, cot):
    df = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
    thieu = [c for c in cot if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: {duong_dan} thiếu cột {thieu}. Sửa quy_dinh.py")
    return df.rename(columns=cot)[list(cot.values())]


# 1. ĐỌC KẾ HOẠCH
def doc_ke_hoach():
    kh = doc_csv(KE_HOACH, qd.COT_KE_HOACH)
    kh["thang"] = kh["thang"].astype(int)
    kh["kh"] = kh["kh"].astype(int)
    trung = kh.duplicated(KHOA + ["thang"], keep=False)
    if trung.any():
        sys.exit(f"LỖI: kế hoạch có {trung.sum()} dòng trùng phòng ban, "
                 "khoản mục, tháng. Gộp lại rồi chạy tiếp.")
    return kh


# 2. ĐỌC SỔ CHI: ngày, số tiền dạng chữ, tên phòng ban
def doc_tien(s):         # "1.250.000" -> 1250000, "-350.000" -> -350000
    t = s.str.replace(r"[\sđ₫]", "", regex=True)
    hop_le = t.str.fullmatch(r"-?(\d{1,3}(\.\d{3})+|\d+)").fillna(False)
    tien = pd.to_numeric(t.where(hop_le).str.replace(".", "", regex=False))
    return tien, ~hop_le


def doc_so_chi(ten_phong):
    th = doc_csv(SO_CHI, qd.COT_THUC_HIEN)
    goc = th[["ngay", "tien", "phong"]].copy()     # giữ lại để báo lỗi
    th["ngay"] = pd.to_datetime(th["ngay"], format=qd.DINH_DANG_NGAY,
                                errors="coerce")
    th["tien"], tien_sai = doc_tien(th["tien"])
    bang_ten = {khoa(t): t for t in ten_phong}
    bang_ten.update({khoa(k): v for k, v in qd.TEN_KHAC.items()})
    th["phong_goc"] = th["phong"]
    th["phong"] = th["phong"].map(lambda t: bang_ten.get(khoa(t)))
    loi = []
    kiem_tra = [(th["ngay"].isna(), "ngày sai định dạng", "ngay"),
                (tien_sai, "số tiền không đọc được", "tien"),
                (th["phong"].isna(), "tên phòng ban lạ", "phong")]
    for mask, mo_ta, cot in kiem_tra:
        if mask.any():
            vd = th.loc[mask].iloc[0]
            loi.append(f"  {mask.sum()} dòng {mo_ta}, ví dụ {vd['ct']}: "
                       f"'{goc.loc[mask, cot].iloc[0]}'")
    if loi:
        print(f"LỖI: sổ chi {len(th)} dòng, chưa so sánh được:")
        print("\n".join(loi))
        print("Sửa file sổ chi, hoặc thêm tên vào TEN_KHAC (quy_dinh.py).")
        sys.exit(1)
    return th


kh = doc_ke_hoach()
phong_thu_tu = list(dict.fromkeys(kh["phong"]))
print(f"Kỳ so sánh: tháng 1 đến tháng {qd.DEN_THANG}/{qd.NAM} (lũy kế)")
print(f"Ngưỡng: cam khi trên {phan_tram(qd.NGUONG_CAM)}, "
      f"đỏ khi trên {phan_tram(qd.NGUONG_DO)} kế hoạch")
print(f"Đọc kế hoạch: {len(kh)} dòng, {len(phong_thu_tu)} phòng ban")
th = doc_so_chi(phong_thu_tu)
lech_ten = int((th["phong"] != th["phong_goc"]).sum())
trong_ky = (th["ngay"].dt.year == qd.NAM) & (th["ngay"].dt.month
                                             <= qd.DEN_THANG)
print(f"Đọc sổ chi: {len(th)} dòng, chuẩn hóa tên phòng ban {lech_ten} dòng")
ngoai_ky = int((~trong_ky).sum())
print(f"  ngoài kỳ (sau tháng {qd.DEN_THANG}): {ngoai_ky} dòng, bỏ qua")
th = th[trong_ky]

# 3. GỘP THEO PHÒNG BAN + KHOẢN MỤC
kh_ky = kh[kh["thang"] <= qd.DEN_THANG]
kh_ky = kh_ky.groupby(KHOA, as_index=False)["kh"].sum()
chi = th.groupby(KHOA, as_index=False)["tien"].sum()
ct = kh_ky.merge(chi, on=KHOA, how="left").fillna({"tien": 0})
ngoai = chi.merge(kh_ky[KHOA], on=KHOA, how="left", indicator=True)
ngoai = ngoai[ngoai["_merge"] == "left_only"].drop(columns="_merge")
print(f"  chi ngoài kế hoạch: {int(th.merge(ngoai, on=KHOA).shape[0])} dòng, "
      f"{len(ngoai)} cặp phòng ban - khoản mục")
ct["chenh"] = ct["tien"] - ct["kh"]
ct["ty_le"] = (ct["tien"] / ct["kh"]).round(4)
ct["tt"] = ct["ty_le"].map(qd.trang_thai)
ct = ct.sort_values("chenh", ascending=False)

pb = ct.groupby("phong").agg(kh=("kh", "sum"), tien=("tien", "sum"))
pb["ngoai"] = ngoai.groupby("phong")["tien"].sum().reindex(pb.index).fillna(0)
pb["th"] = pb["tien"] + pb["ngoai"]
pb["chenh"] = pb["th"] - pb["kh"]
pb["ty_le"] = (pb["th"] / pb["kh"]).round(4)
pb["tt"] = pb["ty_le"].map(qd.trang_thai)
pb["nam"] = kh.groupby("phong")["kh"].sum()
pb["con_lai"] = pb["nam"] - pb["th"]
pb = pb.reindex(phong_thu_tu)

# 4. SOÁT CHÉO: tổng các phòng ban phải bằng tổng sổ chi trong kỳ
khop = int(pb["th"].sum()) == int(th["tien"].sum())
tong_kh, tong_th = pb["kh"].sum(), pb["th"].sum()
print(f"Tổng kế hoạch lũy kế : {so(tong_kh):>15} đồng")
print(f"Tổng thực hiện       : {so(tong_th):>15} đồng")
print(f"Chênh lệch           : {co_dau(tong_th - tong_kh):>15} đồng "
      f"({phan_tram(tong_th / tong_kh)})")
print("Soát chéo: tổng 6 phòng ban so với sổ chi trong kỳ:",
      "khớp" if khop else "LỆCH")
if not khop:
    sys.exit("LỖI: tổng theo phòng ban không khớp sổ chi, kiểm tra lại.")

print("Theo phòng ban (triệu đồng):")
print(f"  {'Phòng ban':<12}{'Kế hoạch':>10}{'Thực hiện':>11}"
      f"{'%':>8}  Trạng thái")
for ten, r in pb.iterrows():
    print(f"  {ten:<12}{trieu(r['kh']):>10}{trieu(r['th']):>11}"
          f"{phan_tram(r['ty_le']):>8}  {r['tt']}")
dem = ct["tt"].value_counts()
print(f"Theo khoản mục ({len(ct)} cặp): "
      f"{dem.get('Vượt nhiều', 0)} vượt nhiều, "
      f"{dem.get('Vượt nhẹ', 0)} vượt nhẹ, "
      f"{dem.get('Trong kế hoạch', 0)} trong kế hoạch")

# 5. XUẤT EXCEL: 4 sheet, tô màu vượt chi
sheet_pb = pb.reset_index().rename(columns={
    "phong": "Phòng ban", "kh": "Kế hoạch lũy kế (đồng)",
    "th": "Thực hiện (đồng)", "ngoai": "Trong đó chi ngoài kế hoạch (đồng)",
    "chenh": "Chênh lệch (đồng)", "ty_le": "% thực hiện",
    "tt": "Trạng thái", "nam": "Kế hoạch cả năm (đồng)",
    "con_lai": "Còn lại cả năm (đồng)"})[[
    "Phòng ban", "Kế hoạch lũy kế (đồng)", "Thực hiện (đồng)",
    "Chênh lệch (đồng)", "% thực hiện", "Trạng thái",
    "Trong đó chi ngoài kế hoạch (đồng)", "Kế hoạch cả năm (đồng)",
    "Còn lại cả năm (đồng)"]]
sheet_ct = ct.rename(columns={
    "phong": "Phòng ban", "muc": "Khoản mục", "kh": "Kế hoạch (đồng)",
    "tien": "Thực hiện (đồng)", "chenh": "Chênh lệch (đồng)",
    "ty_le": "% thực hiện", "tt": "Trạng thái"})
sheet_ngoai = ngoai.rename(columns={
    "phong": "Phòng ban", "muc": "Khoản mục", "tien": "Thực hiện (đồng)"})
ghi_chu = pd.DataFrame({"Mục": [
    "Kỳ so sánh", "Ngưỡng tô màu", "Nguồn dữ liệu", "Dòng ngoài kỳ",
    "Chi ngoài kế hoạch", "Lưu ý"], "Nội dung": [
    f"Lũy kế tháng 1 đến tháng {qd.DEN_THANG}/{qd.NAM}",
    f"Cam: trên {phan_tram(qd.NGUONG_CAM)}; đỏ: trên "
    f"{phan_tram(qd.NGUONG_DO)} kế hoạch",
    f"{KE_HOACH} và {SO_CHI} (dữ liệu giả lập)",
    "Chi sau tháng cuối của kỳ không tính vào so sánh",
    "Khoản mục không có trong kế hoạch: tách riêng, cộng vào thực hiện "
    "của phòng ban",
    "Quy định mẫu của công ty giả định, hãy sửa theo quy chế của bạn"]})
ghi_excel(KET_QUA, {"Theo phòng ban": sheet_pb, "Theo khoản mục": sheet_ct,
                    "Chưa có kế hoạch": sheet_ngoai, "Ghi chú": ghi_chu})
print(f"Đã ghi {KET_QUA}")
