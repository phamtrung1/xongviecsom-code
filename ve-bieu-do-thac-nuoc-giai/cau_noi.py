"""Các hàm tính 'cầu nối' doanh thu: từ tháng trước sang tháng này."""
import pandas as pd


def so_vn(so, le=0):
    """1234567 -> '1.234.567' ; 1234.5 (le=1) -> '1.234,5'."""
    s = f"{so:,.{le}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def doc_du_lieu(duong_dan):
    bang = pd.read_csv(duong_dan)
    bang["Tháng"] = pd.to_datetime(bang["Ngày"], format="%d/%m/%Y"
                                   ).dt.strftime("%Y-%m")
    return bang


def phan_loai_khach(bang, dau, cuoi):
    tong = bang.pivot_table(index="Khách hàng", columns="Tháng",
                            values="Doanh thu", aggfunc="sum", fill_value=0)
    a, b = tong[dau], tong[cuoi]
    loai = pd.Series("Khách cũ mua nhiều hơn", index=tong.index)
    loai[b < a] = "Khách cũ mua ít hơn"
    loai[(a <= 0) & (b > 0)] = "Khách mới"
    loai[(a > 0) & (b <= 0)] = "Khách ngừng mua"
    return loai


def chenh_lech(bang, cot, dau, cuoi):
    tong = bang.pivot_table(index=cot, columns="Tháng", values="Doanh thu",
                            aggfunc="sum", fill_value=0)
    return tong[cuoi] - tong[dau]


def tao_cau_noi(tong_dau, tong_cuoi, delta, top_n=None, ten_khac="Khác"):
    delta = delta.sort_values(ascending=False)
    if top_n and len(delta) > top_n:
        lon = delta.reindex(delta.abs().sort_values(ascending=False)
                            .index[:top_n]).sort_values(ascending=False)
        con_lai = delta.drop(lon.index)
        delta = pd.concat([lon, pd.Series(
            {f"{ten_khac} ({len(con_lai)})": con_lai.sum()})])
    buoc, muc = [{"nhan": "dau", "gia_tri": tong_dau, "tu": 0,
                  "den": tong_dau, "loai": "tong"}], tong_dau
    for nhan, d in delta.items():
        buoc.append({"nhan": nhan, "gia_tri": int(d), "tu": muc,
                     "den": muc + int(d), "loai": "tang" if d >= 0 else "giam"})
        muc += int(d)
    buoc.append({"nhan": "cuoi", "gia_tri": tong_cuoi, "tu": 0,
                 "den": tong_cuoi, "loai": "tong"})
    if muc != tong_cuoi:
        raise SystemExit(f"LỆCH: cộng các bước ra {so_vn(muc)} đ, "
                         f"nhưng tháng sau là {so_vn(tong_cuoi)} đ")
    if min(b["den"] for b in buoc) < 0:
        raise SystemExit("Mức lũy kế xuống dưới 0: cần cách vẽ khác")
    return buoc


def khoang_truc(buoc):
    """Trục dọc (triệu đồng) cắt bớt phần trống phía dưới để thấy bước nhỏ."""
    muc = [m / 1e6 for b in buoc if b["loai"] != "tong"
           for m in (b["tu"], b["den"])]
    thap, cao = min(muc), max(muc)
    duoi = max(0, int((thap - 0.35 * (cao - thap)) // 100 * 100))
    tren = int(cao * 1.04 // 100 * 100 + 100)
    return duoi, tren
