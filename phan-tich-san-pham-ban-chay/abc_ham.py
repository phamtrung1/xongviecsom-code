"""Các hàm dùng chung: đọc file, lọc đơn, cộng theo mã, phân loại ABC."""
import sys

import pandas as pd

import cau_hinh as ch


def so(x, le=0):                 # in số kiểu Việt Nam: 1234567.8 -> 1.234.568
    s = f"{x:,.{le}f}"
    return s.replace(",", " ").replace(".", ",").replace(" ", ".")


def doc_danh_muc(duong_dan=ch.FILE_DANH_MUC):
    dm = pd.read_csv(duong_dan, dtype={"Mã SP": str}, encoding="utf-8-sig")
    return dm.rename(columns=ch.COT_DANH_MUC)[list(ch.COT_DANH_MUC.values())]


# 1. ĐỌC FILE ĐƠN HÀNG, KIỂM TRA CỘT VÀ CỘT SỐ
def doc_don(duong_dan):
    df = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
    thieu = [c for c in ch.COT_DON if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: file thiếu cột {thieu}. Sửa COT_DON trong cau_hinh.py")
    df = df.rename(columns=ch.COT_DON)
    for c in ["so_luong", "don_gia"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    sai = df[df[["so_luong", "don_gia"]].isna().any(axis=1)]
    if len(sai):
        sys.exit(f"LỖI: {len(sai)} dòng có số lượng hoặc đơn giá không phải "
                 f"số, ví dụ đơn {sai['ma_don'].iloc[0]}")
    df["doanh_thu"] = df["so_luong"] * df["don_gia"]
    return df


# 2. KIỂM TRA MÃ LẠ, CHỈ GIỮ ĐƠN ĐÃ GIAO THÀNH CÔNG
def loc_don(df, dm):
    la = df.loc[~df["ma_sp"].isin(dm["ma_sp"]), "ma_sp"]
    if len(la):
        ds = ", ".join(sorted(la.unique()))
        sys.exit(f"LỖI: {len(la)} dòng có mã chưa có trong danh mục: {ds}\n"
                 "Thêm mã vào danh mục sản phẩm (kèm giá vốn, tồn kho) "
                 "rồi chạy lại.")
    giu = df["trang_thai"].isin(ch.TRANG_THAI_TINH)
    return df[giu].copy(), df.loc[~giu, "trang_thai"].value_counts()


# 3. CỘNG THEO MÃ SẢN PHẨM, GHÉP VỚI DANH MỤC (giữ cả mã không bán được)
def cong_theo_ma(don, dm):
    bang = (don.groupby("ma_sp")
               .agg(sl_ban=("so_luong", "sum"), so_don=("ma_don", "nunique"),
                    doanh_thu=("doanh_thu", "sum"))
               .reset_index())
    bang = dm.merge(bang, on="ma_sp", how="left")
    cot = ["sl_ban", "so_don", "doanh_thu"]
    bang[cot] = bang[cot].fillna(0)
    bang["lai_gop"] = bang["doanh_thu"] - bang["sl_ban"] * bang["gia_von"]
    bang["gia_tri_ton"] = bang["ton_kho"] * bang["gia_von"]
    return bang


# 4. PHÂN LOẠI ABC THEO MỘT CỘT BẤT KỲ (doanh thu, lãi gộp, số lượng...)
def phan_loai_abc(bang, cot):
    b = bang.sort_values([cot, "ma_sp"], ascending=[False, True])
    b = b.reset_index(drop=True)
    co_ban = b[cot] > 0
    b["ty_trong"] = (b[cot] / b.loc[co_ban, cot].sum()).where(co_ban, 0)
    b["luy_ke"] = b["ty_trong"].cumsum()
    truoc = b["luy_ke"] - b["ty_trong"]        # lũy kế TRƯỚC khi cộng mã này
    b["nhom"] = "C"
    b.loc[truoc < ch.NGUONG_B, "nhom"] = "B"
    b.loc[truoc < ch.NGUONG_A, "nhom"] = "A"
    b.loc[~co_ban, "nhom"] = ch.KHONG_BAN
    b.insert(0, "hang", range(1, len(b) + 1))
    return b


def tom_tat(b, cot="doanh_thu"):          # mỗi nhóm một dòng
    t = (b.groupby("nhom")
          .agg(so_ma=("ma_sp", "size"), gia_tri=(cot, "sum"),
               gia_tri_ton=("gia_tri_ton", "sum"))
          .reindex(["A", "B", "C", ch.KHONG_BAN]).fillna(0))
    for c in ["so_ma", "gia_tri", "gia_tri_ton"]:
        t["pt_" + c] = t[c] / t[c].sum()
    return t
