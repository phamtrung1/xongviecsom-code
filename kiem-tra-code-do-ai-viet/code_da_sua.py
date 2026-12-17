"""Bản đã sửa sau khi chạy kiem_tra.py. Nguyên tắc: không đoán,
gặp dữ liệu lạ thì dừng lại và báo rõ dòng nào."""
import pandas as pd

NGUONG_THUONG = 150_000_000
DANH_MUC = ["Hà Nội", "Hải Phòng", "Đà Nẵng", "Cần Thơ"]


def doc_so_tien(cot):
    so = cot.astype(str).str.strip().str.replace(".", "", regex=False)
    sai = so[~so.str.fullmatch(r"\d+")]
    if len(sai):
        raise ValueError(f"{len(sai)} ô số tiền lạ, ví dụ {sai.iloc[0]!r}")
    return so.astype("int64")


def doc_ngay(cot):
    return pd.to_datetime(cot, format="%d/%m/%Y")


def chuan_chi_nhanh(cot):
    bang = {ten.casefold(): ten for ten in DANH_MUC}
    kq = cot.str.strip().str.casefold().map(bang)
    if kq.isna().any():
        raise ValueError(f"Chi nhánh lạ: {sorted(cot[kq.isna()].unique())}")
    return kq


def du_thuong(doanh_so):
    return doanh_so >= NGUONG_THUONG


def ghep_ten(don, nv):
    nv = nv.drop_duplicates("Mã NV", keep="last")   # giữ dòng mới nhất
    kq = don.merge(nv, on="Mã NV", how="left", validate="many_to_one")
    if kq["Họ tên"].isna().any():
        raise ValueError("Có mã NV không có trong danh sách nhân viên")
    return kq


def bao_cao(file_don="don_hang_T11.csv", file_nv="nhan_vien.csv"):
    df = pd.read_csv(file_don, dtype=str)
    nv = pd.read_csv(file_nv, dtype=str)
    df["Số tiền"] = doc_so_tien(df["Số tiền"])
    df["Ngày"] = doc_ngay(df["Ngày"])
    df["Chi nhánh"] = chuan_chi_nhanh(df["Chi nhánh"])
    t11 = df[(df["Ngày"].dt.month == 11) & (df["Ngày"].dt.year == 2026)]
    t11 = ghep_ten(t11, nv)
    theo_cn = t11.groupby("Chi nhánh")["Số tiền"].sum()
    theo_nv = t11.groupby(["Mã NV", "Họ tên"])["Số tiền"].sum()
    dat = theo_nv[theo_nv.map(du_thuong)]
    return theo_cn, theo_nv, dat
