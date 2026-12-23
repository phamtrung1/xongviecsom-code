"""Phân nhóm khách hàng theo RFM từ file xuất đơn hàng của shop online."""
import re
import sys

import pandas as pd

import quy_tac as Q

FILE = "du_lieu/don_hang_2025_2026.csv"
so = lambda x: f"{x:,.0f}".replace(",", ".")


def che(s):              # che 3 chữ số giữa khi in ra màn hình
    out, dem = [], 0
    for ch in reversed(str(s)):
        if ch.isdigit():
            dem += 1
            ch = "*" if 4 <= dem <= 6 else ch
        out.append(ch)
    return "".join(reversed(out))


def chuan_hoa_sdt(s):
    """'+84912345678', '0912 345 678', '0912.345.678' -> '0912345678'."""
    chu_so = re.sub(r"\D", "", str(s))           # chỉ giữ chữ số
    if chu_so.startswith("84") and len(chu_so) == 11:
        chu_so = "0" + chu_so[2:]                 # 84xxx -> 0xxx
    return chu_so if re.fullmatch(r"0\d{9}", chu_so) else None


def doc_don_hang(duong_dan):
    df = pd.read_csv(duong_dan, dtype=str, keep_default_na=False)
    thieu = [c for c in Q.COT.values() if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: file thiếu cột {thieu}. Sửa COT trong quy_tac.py")
    df = df.rename(columns={v: k for k, v in Q.COT.items()})
    df["ngay"] = pd.to_datetime(df["ngay"], format=Q.DINH_DANG_NGAY,
                                errors="coerce")
    df["tien"] = pd.to_numeric(df["tien"].str.replace(".", "", regex=False),
                               errors="coerce")
    loi = df[df["ngay"].isna() | df["tien"].isna()]
    if len(loi):
        r = loi.iloc[0]
        sys.exit(f"LỖI: {len(loi)} dòng sai ngày hoặc tiền, ví dụ đơn "
                 f"{r['ma_don']}. Cần ngày dạng dd/mm/yyyy, tiền là số.")
    return df


def lam_sach(df):
    bc = {"doc": len(df)}
    df = df.drop_duplicates(subset="ma_don")      # đơn lặp do gộp file
    bc["lap"] = bc["doc"] - len(df)
    bc["bo_trang_thai"] = df.loc[~df["trang_thai"].isin(Q.TRANG_THAI_TINH),
                                 "trang_thai"].value_counts()
    df = df[df["trang_thai"].isin(Q.TRANG_THAI_TINH)].copy()
    bc["sdt_tho"] = df["sdt"].nunique()
    df["khach"] = df["sdt"].map(chuan_hoa_sdt)
    thieu_sdt = df[df["khach"].isna()]            # để riêng, không đoán
    df = df[df["khach"].notna()].sort_values(["ngay", "ma_don"])
    return df, thieu_sdt, bc


def tinh_rfm(df):
    g = df.groupby("khach")
    rfm = pd.DataFrame({"ten": g["ten"].last(),   # tên ở đơn gần nhất
                        "lan_cuoi": g["ngay"].max(),
                        "so_don": g["ma_don"].nunique(),
                        "tong_tien": g["tien"].sum()})
    rfm["so_ngay"] = (Q.NGAY_CHOT - rfm["lan_cuoi"]).dt.days
    return rfm


def cham_diem(rfm):
    rfm["diem_r"] = pd.cut(rfm["so_ngay"], Q.MOC_R, labels=Q.NHAN_R)
    rfm["diem_f"] = pd.cut(rfm["so_don"], Q.MOC_F, labels=Q.NHAN_F)
    rfm["diem_m"] = pd.qcut(rfm["tong_tien"], Q.SO_PHAN_M,
                            labels=range(1, Q.SO_PHAN_M + 1))
    for c in ("diem_r", "diem_f", "diem_m"):
        rfm[c] = rfm[c].astype(int)
    return rfm


def gan_nhom(rfm):
    def nhom(r):
        for ten, dieu_kien, _ in Q.NHOM:
            if dieu_kien(r.diem_r, r.diem_f, r.diem_m):
                return ten
    rfm["nhom"] = [nhom(r) for r in rfm.itertuples()]
    goi_y = {ten: g for ten, _, g in Q.NHOM}
    rfm["goi_y"] = rfm["nhom"].map(goi_y)
    return rfm


def tong_hop(rfm):
    g = rfm.groupby("nhom")
    th = pd.DataFrame({"so_khach": g.size(), "doanh_thu": g["tong_tien"].sum(),
                       "ngay_tb": g["so_ngay"].mean().round(),
                       "don_tb": g["so_don"].mean().round(1)})
    th = th.reindex([ten for ten, _, _ in Q.NHOM]).fillna(0)
    th["pt_khach"] = (th["so_khach"] / th["so_khach"].sum() * 100).round(1)
    th["pt_doanh_thu"] = (th["doanh_thu"] / th["doanh_thu"].sum()
                          * 100).round(1)
    return th


def chay(duong_dan=FILE):
    df, thieu_sdt, bc = lam_sach(doc_don_hang(duong_dan))
    rfm = gan_nhom(cham_diem(tinh_rfm(df)))
    return df, thieu_sdt, bc, rfm, tong_hop(rfm)


if __name__ == "__main__":
    from xuat_excel import ghi_excel
    duong_dan = sys.argv[1] if len(sys.argv) > 1 else FILE
    df, thieu_sdt, bc, rfm, th = chay(duong_dan)
    print(f"Ngày chốt: {Q.NGAY_CHOT:%d/%m/%Y} · chỉ tính đơn: "
          f"{', '.join(Q.TRANG_THAI_TINH)}")
    print(f"Đọc {so(bc['doc'])} dòng · bỏ {bc['lap']} dòng lặp mã đơn")
    print("Bỏ theo trạng thái: " + ", ".join(
        f"{k} {v}" for k, v in bc["bo_trang_thai"].items()))
    print(f"Đơn không có số điện thoại hợp lệ: {len(thieu_sdt)} "
          "(để riêng, không tính)")
    print(f"Còn {so(len(df))} đơn · {so(bc['sdt_tho'])} kiểu ghi số điện "
          f"thoại -> {so(len(rfm))} khách")
    print(f"{'Nhóm':<14}{'Khách':>6}{'% khách':>9}{'Doanh thu (đ)':>16}"
          f"{'% DT':>7}{'Ngày TB':>9}{'Đơn TB':>8}")
    tp = lambda x: f"{x:.1f}".replace(".", ",")   # 12,5 kiểu Việt Nam
    for ten, r in th.iterrows():
        print(f"{ten:<14}{r.so_khach:>6.0f}{tp(r.pt_khach):>9}"
              f"{so(r.doanh_thu):>16}{tp(r.pt_doanh_thu):>7}"
              f"{r.ngay_tb:>9.0f}{tp(r.don_tb):>8}")
    tong = df["tien"].sum()
    khop = th["so_khach"].sum() == len(rfm) and th["doanh_thu"].sum() == tong
    print(f"Đối chiếu: {so(th['so_khach'].sum())} khách, doanh thu "
          f"{so(tong)} đ -> {'KHỚP' if khop else 'LỆCH'}")
    n = ((rfm["so_don"] >= 3) & (rfm["so_ngay"] > 120)).sum()
    print(f"Soát lại: khách từ 3 đơn và hơn 120 ngày chưa mua = {n}")
    ten_file = ghi_excel(rfm, th, thieu_sdt)
    print(f"Đã ghi {ten_file}")
