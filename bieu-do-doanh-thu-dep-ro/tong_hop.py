"""Đọc file bán hàng, bỏ tháng chưa kết thúc, tổng hợp 4 bảng cho 4 câu hỏi.
Đơn vị trong mọi bảng: triệu đồng, làm tròn 1 chữ số thập phân."""
import calendar
import sys

import pandas as pd

FILE = "du_lieu/ban_hang_2025_2026.csv"
TRIEU = 1_000_000


def doc_du_lieu(file=FILE):
    df = pd.read_csv(file, dtype={"Ngày": str})
    df["Ngày"] = pd.to_datetime(df["Ngày"], format="%d/%m/%Y", errors="coerce")
    if df["Ngày"].isna().any():
        sys.exit(f"Có {df['Ngày'].isna().sum()} dòng sai định dạng ngày")
    cuoi = df["Ngày"].max()
    so_ngay = calendar.monthrange(cuoi.year, cuoi.month)[1]
    if cuoi.day < so_ngay:  # tháng cuối chưa kết thúc: tách riêng, không vẽ
        do_dang = df["Ngày"].dt.to_period("M") == cuoi.to_period("M")
        print(f"Tháng {cuoi:%m/%Y} mới có dữ liệu {cuoi.day}/{so_ngay} ngày:"
              " tạm bỏ khỏi biểu đồ")
        df = df[~do_dang]
    df["Năm"], df["Tháng"] = df["Ngày"].dt.year, df["Ngày"].dt.month
    return df


def tong_hop(df):
    nam_nay = df["Năm"].max()
    thang_co = df.loc[df["Năm"] == nam_nay, "Tháng"].unique()
    cung_ky = df[df["Tháng"].isin(thang_co)]           # so cùng các tháng
    nay = cung_ky[cung_ky["Năm"] == nam_nay]

    # Câu 1: xu hướng theo tháng, hai năm cạnh nhau
    thang = cung_ky.pivot_table(index="Tháng", columns="Năm",
                                values="Thành tiền", aggfunc="sum",
                                ).rename_axis(columns=None) / TRIEU

    # Câu 2: nhóm hàng, xếp từ lớn đến nhỏ, kèm tỷ trọng
    nhom = (nay.groupby("Nhóm hàng")["Thành tiền"].sum() / TRIEU
            ).sort_values(ascending=False).to_frame("Doanh thu")
    nhom["Tỷ trọng %"] = nhom["Doanh thu"] / nhom["Doanh thu"].sum() * 100

    # Câu 3: cửa hàng, cùng kỳ năm trước cạnh năm nay
    ch = cung_ky.pivot_table(index="Cửa hàng", columns="Năm",
                             values="Thành tiền", aggfunc="sum",
                             ).rename_axis(columns=None) / TRIEU
    ch["Tăng giảm %"] = (ch[nam_nay] / ch[nam_nay - 1] - 1) * 100
    ch = ch.sort_values(nam_nay, ascending=False)

    # Câu 4: thực tế so với chỉ tiêu từng tháng
    ct = pd.read_csv("du_lieu/chi_tieu_2026.csv")
    ct["Tháng"] = ct["Tháng"].str[:2].astype(int)
    ct = ct.set_index("Tháng")["Chỉ tiêu (đồng)"] / TRIEU
    dat = pd.DataFrame({"Thực tế": thang[nam_nay],
                        "Chỉ tiêu": ct.reindex(thang.index)})
    dat["Đạt %"] = dat["Thực tế"] / dat["Chỉ tiêu"] * 100

    lam_tron = lambda b: b.round(1)
    return {"thang": lam_tron(thang), "nhom": lam_tron(nhom),
            "cua_hang": lam_tron(ch), "chi_tieu": lam_tron(dat)}


def so(x):  # 1234.5 -> "1.234,5"
    return f"{x:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".")


if __name__ == "__main__":
    df = doc_du_lieu()
    b = tong_hop(df)
    t = b["thang"]
    print(f"Dùng {len(df):_} dòng, tháng 1–{t.index.max()} của mỗi năm"
          .replace("_", "."))
    tang = (t[2026] > t[2025]).sum()
    print(f"[1] Tháng 2026 cao hơn cùng tháng 2025: {tang}/{len(t)} tháng")
    for th in (1, 2):
        print(f"    Tháng {th}: 2025 {so(t.loc[th, 2025])} → "
              f"2026 {so(t.loc[th, 2026])} triệu")
    n = b["nhom"]
    print(f"[2] Nhóm lớn nhất: {n.index[0]} {so(n.iloc[0, 0])} triệu "
          f"({so(n.iloc[0, 1])}%)")
    print(f"    Nhóm nhỏ nhất: {n.index[-1]} {so(n.iloc[-1, 0])} triệu "
          f"({so(n.iloc[-1, 1])}%)")
    print("[3] Cửa hàng, tháng 1–11: 2025 → 2026")
    for ten, r in b["cua_hang"].iterrows():
        pct = f"{r['Tăng giảm %']:+.1f}".replace(".", ",")
        print(f"    {ten:<9}{so(r[2025]):>8} →{so(r[2026]):>8} triệu"
              f"  ({pct}%)")
    c = b["chi_tieu"]
    hut = c[c["Đạt %"] < 100]
    print(f"[4] Đạt chỉ tiêu {len(c) - len(hut)}/{len(c)} tháng. Tháng hụt:")
    hut = [f"T{i} {so(r['Đạt %'])}%" for i, r in hut.iterrows()]
    for i in range(0, len(hut), 5):
        print("    " + " · ".join(hut[i:i + 5]))
