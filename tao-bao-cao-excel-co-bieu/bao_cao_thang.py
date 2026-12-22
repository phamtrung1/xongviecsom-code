"""Báo cáo bán hàng tháng: một lệnh ra file Excel có sẵn 3 biểu đồ.
  python bao_cao_thang.py                 báo cáo tháng trước (theo hôm nay)
  python bao_cao_thang.py 2026-10         báo cáo một tháng bất kỳ
  python bao_cao_thang.py --tu 2026-01 --den 2026-11    làm lại nhiều tháng
"""
import argparse
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

import cau_hinh as CH
from xuat_excel import ghi_bao_cao


def so(x, le=1):                                # 1234.5 -> "1.234,5"
    return f"{x:,.{le}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def nhan(thang):                                # "2026-11" -> "11/2026"
    return f"{thang[5:]}/{thang[:4]}"


def lui(thang, k=1):                            # "2026-01", 1 -> "2025-12"
    return str(pd.Period(thang, "M") - k)


def thang_truoc(ngay):                          # 17/12/2026 -> "2026-11"
    return (ngay.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")


def dung(*dong):
    print("DỪNG:", *dong, sep="\n  ")
    sys.exit(1)


def doc_thang(thang, bat_buoc=True):
    f = Path(CH.THU_MUC_VAO) / CH.MAU_TEN_FILE.format(thang=thang)
    if not f.exists():
        if bat_buoc:
            dung(f"không thấy file {f}")
        return None
    df = pd.read_csv(f, dtype=str, encoding="utf-8-sig")
    thieu = [c for c in CH.COT if c not in df.columns]
    if thieu:
        dung(f"{f.name} thiếu cột: {', '.join(thieu)}")
    df = df.rename(columns=CH.COT)[list(CH.COT.values())]
    df["ngay"] = pd.to_datetime(df["ngay"], format=CH.DINH_DANG_NGAY,
                                errors="coerce")
    df["tien"] = pd.to_numeric(df["tien"], errors="coerce")
    if df["ngay"].isna().any() or df["tien"].isna().any():
        dung(f"{f.name}: có dòng sai ngày hoặc sai số tiền")
    if (df["ngay"].dt.strftime("%Y-%m") != thang).any():
        dung(f"{f.name}: có đơn không thuộc tháng {nhan(thang)}")
    df["huy"] = df["trang_thai"].isin(CH.BO_QUA_TRANG_THAI)
    return df


def chi_so(df):
    d = df[~df["huy"]]
    return {"Doanh thu (triệu đồng)": round(d["tien"].sum() / 1e6, 3),
            "Số đơn": len(d),
            "Giá trị TB/đơn (triệu đồng)": round(d["tien"].mean() / 1e6, 3),
            "Số khách mua": d["khach"].nunique(),
            "Đơn hủy (không tính)": int(df["huy"].sum())}


def theo(df, cot):
    return (df[~df["huy"]].groupby(cot)["tien"].sum() / 1e6).round(3)


def tang_giam(bang, nay, truoc):
    if truoc in bang:
        p = (bang[nay] / bang[truoc] - 1) * 100
        bang["Tăng giảm %"] = p.where(bang[truoc] > 0).round(1)
    return bang


def tong_hop(thang, nay, truoc):
    T, Tt = f"T{nhan(thang)}", f"T{nhan(lui(thang))}"
    cot = {Tt: truoc, T: nay} if truoc is not None else {T: nay}
    tom = pd.DataFrame({k: chi_so(v) for k, v in cot.items()})
    nhom = pd.DataFrame({k: theo(v, "nhom") for k, v in cot.items()})
    nhom = nhom.fillna(0).sort_values(T, ascending=False)
    nv = pd.DataFrame({k: theo(v, "nhan_vien") for k, v in
                       reversed(cot.items())}).sort_values(T, ascending=False)
    nv["Số đơn"] = nay[~nay["huy"]].groupby("nhan_vien").size()
    xu = []
    for k in range(CH.SO_THANG_XU_HUONG - 1, -1, -1):
        df = nay if k == 0 else doc_thang(lui(thang, k), bat_buoc=False)
        if df is not None:
            c = chi_so(df)
            xu.append([f"T{nhan(lui(thang, k))}", c["Doanh thu (triệu đồng)"],
                       c["Số đơn"]])
    xu = pd.DataFrame(xu, columns=["Tháng", "Doanh thu (triệu đồng)", "Số đơn"])
    don = nay.drop(columns="huy").rename(columns={v: k for k, v in
                                                  CH.COT.items()})
    return {
        "Tóm tắt": (tang_giam(tom, T, Tt).rename_axis("Chỉ số")
                    .reset_index(), None),
        "Nhóm hàng": (tang_giam(nhom, T, Tt).rename_axis("Nhóm hàng")
                      .reset_index(), ("cot", 2, 1 + len(cot),
                                       f"Doanh thu theo nhóm hàng, {T}")),
        "Nhân viên": (tang_giam(nv, T, Tt).rename_axis("Nhân viên")
                      .reset_index(), ("ngang", 2, 2,
                                       f"Doanh thu theo nhân viên, {T}")),
        "Xu hướng": (xu, ("duong", 2, 2, f"Doanh thu {len(xu)} tháng gần nhất")),
        "Đơn hàng": (don, None)}


def lam_mot_thang(thang, ngay_chay, cho_phep_thieu, chi_tiet=True):
    het = pd.Period(thang, "M").end_time.date()
    if ngay_chay <= het and not cho_phep_thieu:
        dung(f"tháng {nhan(thang)} chưa kết thúc "
             f"(ngày chạy {ngay_chay:%d/%m/%Y}), số liệu chưa đủ.",
             "Chạy lại sau ngày cuối tháng, hoặc thêm --cho-phep-thieu",
             "nếu chỉ cần báo cáo tạm.")
    nay = doc_thang(thang)
    truoc = doc_thang(lui(thang), bat_buoc=False)
    sheets = tong_hop(thang, nay, truoc)
    ra = Path(CH.THU_MUC_RA) / CH.TEN_BAO_CAO.format(thang=thang)
    ra.parent.mkdir(exist_ok=True)
    so_bd = ghi_bao_cao(ra, sheets)
    tom = sheets["Tóm tắt"][0].set_index("Chỉ số")
    T = f"T{nhan(thang)}"
    if not chi_tiet:
        ghi_chu = "" if truoc is not None else "  (chưa có tháng trước)"
        print(f"  {nhan(thang)}  {so(tom.loc[tom.index[0], T]):>7} triệu  "
              f"{tom.loc['Số đơn', T]:>4.0f} đơn  {so_bd} biểu đồ{ghi_chu}")
        return
    huy = nay[nay["huy"]]
    print(f"Báo cáo tháng {nhan(thang)} · ngày chạy {ngay_chay:%d/%m/%Y}")
    print(f"  Đọc {CH.MAU_TEN_FILE.format(thang=thang)}: {len(nay)} dòng, "
          f"từ {nay['ngay'].min():%d/%m} đến {nay['ngay'].max():%d/%m}")
    print(f"  Bỏ {len(huy)} đơn \"Đã hủy\": {so(huy['tien'].sum() / 1e6)}"
          " triệu đồng không tính vào doanh thu")
    print(f"  So với tháng {nhan(lui(thang))}: "
          + ("có file" if truoc is not None else "không có file")
          + f" · xu hướng: {len(sheets['Xu hướng'][0])}/"
          f"{CH.SO_THANG_XU_HUONG} tháng có số liệu")
    print(f"  {'Chỉ số':<29}" + "".join(f"{c:>12}" for c in tom.columns))
    for ten, r in tom.iterrows():
        o = [so(r[c], 1 if "triệu" in ten else 0) for c in tom.columns
             if c != "Tăng giảm %"]
        if "Tăng giảm %" in tom:
            p = r["Tăng giảm %"]
            o.append(f"{p:+.1f}%".replace(".", ",") if pd.notna(p) else "")
        print(f"  {ten:<29}" + "".join(f"{x:>12}" for x in o))
    if truoc is not None:
        moi = sorted(set(nay["nhan_vien"]) - set(truoc["nhan_vien"]))
        if moi:
            print(f"  Nhân viên mới so với tháng trước: {', '.join(moi)}")
    print(f"Đã ghi {ra} · {len(sheets)} sheet · {so_bd} biểu đồ")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Báo cáo bán hàng tháng")
    ap.add_argument("thang", nargs="?", help="dạng 2026-11; trống = tháng trước")
    ap.add_argument("--tu", help="tháng đầu khi làm lại nhiều tháng")
    ap.add_argument("--den", help="tháng cuối khi làm lại nhiều tháng")
    ap.add_argument("--ngay-chay", help="dd/mm/yyyy; mặc định là hôm nay")
    ap.add_argument("--cho-phep-thieu", action="store_true")
    a = ap.parse_args()
    ngay = (datetime.strptime(a.ngay_chay, "%d/%m/%Y").date()
            if a.ngay_chay else date.today())
    if a.tu:
        ds = [str(p) for p in pd.period_range(a.tu, a.den or a.tu, freq="M")]
        print(f"Làm lại {len(ds)} báo cáo tháng:")
        for t in ds:
            lam_mot_thang(t, ngay, a.cho_phep_thieu, chi_tiet=False)
        print(f"Đã ghi {len(ds)} file vào thư mục {CH.THU_MUC_RA}/")
    else:
        lam_mot_thang(a.thang or thang_truoc(ngay), ngay, a.cho_phep_thieu)
