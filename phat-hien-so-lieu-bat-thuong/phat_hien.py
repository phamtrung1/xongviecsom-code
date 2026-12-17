"""Phát hiện chi phí bất thường: so mỗi khoản mục của mỗi chi nhánh với chính
nó trong 6 tháng liền trước. Cách dùng: python phat_hien.py [file_so_chi.xlsx]"""
import sys

import numpy as np
import pandas as pd

import quy_tac as Q
from quy_tac import vnd


def doc_so_chi(duong_dan):
    goc = pd.read_excel(duong_dan, dtype={"Số phiếu": str})
    thieu = [c for c in Q.COT if c not in goc.columns]
    if thieu:
        sys.exit(f"LỖI: thiếu cột {thieu}. Cột đang có: {list(goc.columns)}")
    df = goc.rename(columns=Q.COT)[list(Q.COT.values())]
    if not pd.api.types.is_datetime64_any_dtype(df["ngay"]):
        df["ngay"] = pd.to_datetime(df["ngay"], format=Q.DINH_DANG_NGAY,
                                    errors="coerce")
    df["so_tien"] = pd.to_numeric(df["so_tien"], errors="coerce")
    loi = df["ngay"].isna() | df["so_tien"].isna()
    if loi.any():                      # không đoán, không coi ô lỗi là 0
        print(f"LỖI: {loi.sum()} dòng có ngày hoặc số tiền không đọc được:")
        for i in goc[loi].index[:5]:
            gt = goc.at[i, "Số tiền"]
            print(f"  dòng {i + 2}: {goc.at[i, 'Số phiếu']}  số tiền = "
                  f"{'(ô trống)' if pd.isna(gt) else repr(gt)}")
        print("Cách sửa: ghi số tiền dạng số (2500000), rồi chạy lại.")
        sys.exit(1)
    df["thang"] = df["ngay"].dt.to_period("M")
    return df


def tong_theo_thang(df):
    """Mỗi dòng một cặp (chi nhánh, khoản mục), mỗi cột một tháng."""
    bang = df.pivot_table(index=["chi_nhanh", "khoan_muc"], columns="thang",
                          values="so_tien", aggfunc="sum", fill_value=0)
    du = pd.period_range(bang.columns.min(), bang.columns.max(), freq="M")
    return bang.reindex(columns=du, fill_value=0)


def lech_tuyet_doi(x):
    return np.median(np.abs(x - np.median(x)))


def cham_diem(bang):
    kq = []
    for (cn, km), chuoi in bang.iterrows():
        truoc = chuoi.shift(1).rolling(Q.SO_THANG_LICH_SU)  # chỉ tháng trước
        muc = truoc.median()
        mad = truoc.apply(lech_tuyet_doi, raw=True) * 1.4826
        san = np.maximum(muc * Q.SAN_TY_LE, Q.SAN_TIEN)
        do_lech = np.maximum(mad, san)
        kq.append(pd.DataFrame({
            "thang": chuoi.index, "chi_nhanh": cn, "khoan_muc": km,
            "thuc_chi": chuoi.values, "muc_thuong": muc.values,
            "chenh": (chuoi - muc).values,
            "diem": ((chuoi - muc) / do_lech).values,
            "cung_ky": chuoi.shift(12).values}))
    kq = pd.concat(kq, ignore_index=True).dropna(subset=["diem"])
    kq["bat_thuong"] = (kq["diem"].abs() >= Q.DIEM_NGUONG) \
        & (kq["chenh"].abs() >= Q.NGUONG_TIEN)
    return kq


def soi_tung_phieu(df):
    """Phiếu lớn gấp nhiều lần phiếu thường của cùng chi nhánh, khoản mục."""
    ra, dau = [], df["thang"].min()
    for _, p in df.groupby(["chi_nhanh", "khoan_muc"]):
        for t in p["thang"].unique():
            cu = p[(p["thang"] < t) & (p["thang"] >= t - Q.SO_THANG_LICH_SU)]
            if t - Q.SO_THANG_LICH_SU < dau or cu.empty:
                continue                       # chưa đủ lịch sử để so
            thuong = cu["so_tien"].median()
            nay = p[p["thang"] == t]
            lon = nay[(nay["so_tien"] >= Q.GAP_GO_THUA_0 * thuong)
                      & (nay["so_tien"] >= Q.NGUONG_PHIEU)]
            ra.append(lon.assign(phieu_thuong=thuong,
                                 gap=lon["so_tien"] / thuong))
    return pd.concat(ra).sort_values("ngay")


def goi_y(df, r):
    """Gợi ý chỗ bắt đầu kiểm tra, KHÔNG phải kết luận."""
    p = df[(df["chi_nhanh"] == r.chi_nhanh) & (df["khoan_muc"] == r.khoan_muc)]
    nay = p[p["thang"] == r.thang]
    ky = pd.period_range(r.thang - Q.SO_THANG_LICH_SU, r.thang - 1, freq="M")
    cu = p[p["thang"].isin(ky)]
    so_thuong = cu.groupby("thang").size().reindex(ky, fill_value=0).median()
    trung = nay["so_phieu"].duplicated().sum()
    if trung:
        return f"{trung} phiếu trùng số: kiểm tra nhập hai lần"
    if r.chenh < 0:
        return f"Thường {so_thuong:.0f} phiếu, tháng này {len(nay)}: thiếu phiếu?"
    lon = nay.loc[nay["so_tien"].idxmax()]
    gap = lon["so_tien"] / cu["so_tien"].median()
    if gap >= Q.GAP_GO_THUA_0:
        return f"{lon['so_phieu']} gấp {gap:.0f} lần phiếu thường: thừa số 0?"
    if len(nay) >= 2 * so_thuong:
        return f"Số phiếu tăng từ {so_thuong:.0f} lên {len(nay)}"
    return f"Lớn nhất: {lon['so_phieu']} {lon['dien_giai']}"


def main():
    file = sys.argv[1] if len(sys.argv) > 1 else \
        "du_lieu/so_chi_phi_2025_2026.xlsx"
    df = doc_so_chi(file)
    bang = tong_theo_thang(df)
    kq = cham_diem(bang)
    print(f"Đọc {vnd(len(df))} phiếu chi · {df['chi_nhanh'].nunique()} chi "
          f"nhánh · {df['khoan_muc'].nunique()} khoản mục · "
          f"{bang.columns[0].strftime('%m/%Y')} - "
          f"{bang.columns[-1].strftime('%m/%Y')}")
    diem = str(Q.DIEM_NGUONG).replace(".", ",")
    print(f"Quy tắc: trung vị {Q.SO_THANG_LICH_SU} tháng trước · "
          f"điểm lệch từ {diem} · chênh từ {vnd(Q.NGUONG_TIEN)} đ")
    so_thang = kq["thang"].nunique()
    print(f"Đã xét {so_thang} tháng x {len(bang)} khoản = {len(kq)} ô số liệu")
    bt = kq[kq["bat_thuong"]].sort_values(["thang", "chi_nhanh"]).copy()
    bt["goi_y"] = [goi_y(df, r) for r in bt.itertuples()]
    tang = (bt["chenh"] > 0).sum()
    print(f"Cần xem: {len(bt)} ô ({tang} tăng, {len(bt) - tang} giảm)")
    for r in bt.itertuples():
        dau = "+" if r.chenh > 0 else "-"
        diem = f"{r.diem:>5.1f}".replace(".", ",")
        print(f"  {r.thang.strftime('%m/%Y')} {r.chi_nhanh:<9}"
              f"{r.khoan_muc:<19}{vnd(r.thuc_chi):>12}  "
              f"{dau}{vnd(abs(r.chenh)):>10}  điểm {diem}")
    pl = soi_tung_phieu(df)
    print(f"Soi từng phiếu: {len(pl)} phiếu từ {vnd(Q.NGUONG_PHIEU)} đ, "
          f"gấp {Q.GAP_GO_THUA_0} lần phiếu thường trở lên")
    for r in pl.itertuples():
        print(f"  {r.so_phieu} {r.chi_nhanh:<9}{r.khoan_muc:<19}"
              f"{vnd(r.so_tien):>11}  gấp {r.gap:.0f} lần")
    from xuat_excel import ghi_excel
    ghi_excel(df, bang, bt, pl, Q.FILE_KET_QUA)
    print(f"Đã ghi {Q.FILE_KET_QUA} (5 sheet)")


if __name__ == "__main__":
    main()
