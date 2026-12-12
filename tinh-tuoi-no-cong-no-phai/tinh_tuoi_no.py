"""Tính tuổi nợ công nợ phải thu từ danh sách hóa đơn (.csv).

Chạy:  python tinh_tuoi_no.py [file.csv] [--tu hoa_don|han]
"""
import argparse
import sys

import pandas as pd

import quy_dinh as qd
from xuat_excel import ghi_excel

TEN = {v: k for k, v in qd.COT.items()}      # tên ngắn -> tên cột trong file


def so(x):                                   # 1234567 -> 1.234.567
    return f"{x:,.0f}".replace(",", ".")


def phan_tram(x):                            # 35.24 -> 35,2%
    return f"{x:.1f}%".replace(".", ",")


# 1. ĐỌC FILE VÀ KIỂM TRA KIỂU DỮ LIỆU
def doc_file(duong_dan):
    df = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
    thieu = [c for c in qd.COT if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: file thiếu cột {thieu}. Sửa mục COT trong quy_dinh.py")
    df = df.rename(columns=qd.COT)[list(qd.COT.values())]
    for c in df.columns:
        df[c] = df[c].str.strip()
    for c in ("ngay_hd", "han"):
        ngay = pd.to_datetime(df[c], format=qd.DINH_DANG_NGAY, errors="coerce")
        sai = df.loc[ngay.isna(), c]
        if len(sai):
            sys.exit(f"LỖI: cột '{TEN[c]}' có {so(len(sai))}/{so(len(df))} "
                     f"dòng sai ngày, ví dụ '{sai.iloc[0]}'.\n"
                     "Cần dạng ngày/tháng/năm, ví dụ 05/09/2026.")
        df[c] = ngay
    for c in ("so_tien", "da_thu"):
        n = pd.to_numeric(df[c], errors="coerce")
        sai = df.loc[n.isna(), c]
        if len(sai):
            sys.exit(f"LỖI: cột '{TEN[c]}' có {so(len(sai))}/{so(len(df))} "
                     f"dòng không phải số, ví dụ '{sai.iloc[0]}'.\n"
                     "Cần số nguyên, không có dấu chấm hay phẩy "
                     "phân cách, ví dụ 12500000.")
        df[c] = n.astype("int64")
    return df


# 2. BỎ DÒNG XUẤT LẶP; CÙNG SỐ HÓA ĐƠN MÀ NỘI DUNG KHÁC THÌ DỪNG
def bo_trung(df):
    lap = df.duplicated(keep="first")
    df = df[~lap].copy()
    khac = df[df.duplicated("so_hd", keep=False)]
    if len(khac):
        sys.exit(f"LỖI: số hóa đơn {khac['so_hd'].iloc[0]} xuất hiện nhiều "
                 "lần với nội dung khác nhau. Kiểm tra lại file gốc.")
    return df, int(lap.sum())


# 3. TÁCH HÓA ĐƠN CẦN KIỂM TRA, ĐÃ THU ĐỦ, CÒN NỢ
def phan_loai(df, chot):
    df = df.copy()
    df["con_no"] = df["so_tien"] - df["da_thu"]
    df["van_de"] = ""
    df.loc[df["han"] < df["ngay_hd"], "van_de"] = "Hạn trước ngày hóa đơn"
    df.loc[df["con_no"] < 0, "van_de"] = "Đã thu nhiều hơn số tiền"
    df.loc[df["ngay_hd"] > chot, "van_de"] = "Ngày hóa đơn sau ngày chốt"
    can_kt = df[df["van_de"] != ""]
    ok = df[df["van_de"] == ""]
    da_thu_du = ok[ok["con_no"] == 0]
    con_no = ok[ok["con_no"] > 0].copy()
    return con_no, da_thu_du, can_kt


# 4. TÍNH TUỔI NỢ VÀ GÁN NHÓM
def tinh_tuoi(con_no, chot, cach):
    moc = con_no["ngay_hd"] if cach == "ngay_hoa_don" else con_no["han"]
    con_no["tuoi"] = (chot - moc).dt.days
    ten = [t for t, _ in qd.NHOM]
    gioi_han = [g for _, g in qd.NHOM if g is not None]
    cat = [float("-inf")] + gioi_han + [float("inf")]
    nhan = ten
    if cach == "ngay_den_han":                 # tuổi nợ <= 0: chưa đến hạn
        cat = [float("-inf"), 0] + gioi_han + [float("inf")]
        nhan = [qd.CHUA_DEN_HAN] + ten
    con_no["nhom"] = pd.cut(con_no["tuoi"], bins=cat, labels=nhan)
    return con_no, nhan


def tong_hop(con_no, nhan):
    g = con_no.groupby("nhom", observed=False).agg(
        so_hd=("so_hd", "count"), so_tien=("con_no", "sum"))
    g = g.reindex(nhan)
    g["ty_le"] = g["so_tien"] / g["so_tien"].sum() * 100
    return g


def theo_khach(con_no, nhan):
    m = con_no.groupby(["khach", "nhom"], observed=False)["con_no"].sum()
    m = m.unstack(fill_value=0).reindex(columns=nhan, fill_value=0)
    m["Tổng còn nợ"] = m.sum(axis=1)
    return m.sort_values("Tổng còn nợ", ascending=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", default="du_lieu/hoa_don_T09_2026.csv")
    ap.add_argument("--tu", choices=["hoa_don", "han"], default=None)
    a = ap.parse_args()
    cach = {"hoa_don": "ngay_hoa_don", "han": "ngay_den_han"}.get(
        a.tu, qd.CACH_TINH)
    chot = pd.Timestamp(pd.to_datetime(qd.NGAY_CHOT, format=qd.DINH_DANG_NGAY))
    tu = "ngày hóa đơn" if cach == "ngay_hoa_don" else "ngày đến hạn"
    print(f"Ngày chốt {qd.NGAY_CHOT} · tuổi nợ tính từ {tu}")

    df = doc_file(a.file)
    n_doc = len(df)
    df, n_lap = bo_trung(df)
    print(f"Đọc {so(n_doc)} dòng, bỏ {n_lap} dòng xuất lặp "
          f"-> {so(len(df))} hóa đơn")

    con_no, da_thu_du, can_kt = phan_loai(df, chot)
    print(f"Đã thu đủ: {len(da_thu_du)} · cần kiểm tra: {len(can_kt)} · "
          f"còn nợ: {len(con_no)}")
    con_no, nhan = tinh_tuoi(con_no, chot, cach)
    tong = int(con_no["con_no"].sum())
    print(f"Tổng phải thu còn lại: {so(tong)} đồng")

    g = tong_hop(con_no, nhan)
    assert int(g["so_tien"].sum()) == tong and int(g["so_hd"].sum()) == len(con_no)
    print(f"{'Nhóm tuổi nợ':<15}{'Số HĐ':>6}{'Số tiền (đồng)':>19}{'Tỷ lệ':>9}")
    for ten, r in g.iterrows():
        print(f"{ten:<15}{int(r['so_hd']):>6}{so(r['so_tien']):>19}"
              f"{phan_tram(r['ty_le']):>9}")
    print("Kiểm tra: tổng các nhóm khớp tổng còn nợ")

    kh = theo_khach(con_no, nhan)
    ten_cot = "Trên 90 ngày"
    lon = kh[kh[ten_cot] > 0].sort_values(ten_cot, ascending=False)
    if len(lon):
        t = lon.index[0]
        print(f"Quá 90 ngày: {len(lon)} khách, nhiều nhất {t}: "
              f"{so(lon.iloc[0][ten_cot])} đồng")

    ten_file = "cong_no_tuoi_no_T09_2026"
    if cach == "ngay_den_han":
        ten_file += "_tu_han"
    ghi_excel(f"{ten_file}.xlsx", g, kh, con_no, can_kt, {
        "Ngày chốt": qd.NGAY_CHOT, "Tuổi nợ tính từ": tu,
        "File nguồn": a.file, "Dòng xuất lặp đã bỏ": n_lap,
        "Hóa đơn đã thu đủ (không tính)": len(da_thu_du),
        "Hóa đơn cần kiểm tra (chưa tính)": len(can_kt)})
    print(f"Đã ghi {ten_file}.xlsx")


main()
