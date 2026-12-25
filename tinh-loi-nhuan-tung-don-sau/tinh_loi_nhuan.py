"""Tính lợi nhuận từng đơn sau phí sàn, phí vận chuyển và giá vốn."""
import sys
from decimal import ROUND_HALF_UP, Decimal

import pandas as pd

from phi_mau import BAO_BI, PHI_HOAN_THEO_SHIP, PHI_KENH
from xuat_excel import ghi_excel

FILE_DON = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/don_hang_T11_2026.csv"
FILE_GIA_VON = "du_lieu/gia_von.xlsx"
FILE_KQ = "loi_nhuan_T11_2026.xlsx"
COT_TIEN = ["Đơn giá", "Giảm giá của shop", "Phí ship khách trả",
            "Phí ship thực tế"]
COT_CAP_DON = ["Ngày đặt", "Kênh bán", "Trạng thái", "Giảm giá của shop",
               "Phí ship khách trả", "Phí ship thực tế"]


def so_tien(chu):
    """'189.000' hoặc '189.000 đ' -> 189000. Chữ lạ thì báo lỗi, không đoán."""
    s = str(chu).replace("đ", "").replace(" ", "").replace(".", "")
    if not s.isdigit():
        raise ValueError(f"Không đọc được số tiền: {chu!r}")
    return int(s)


def lam_tron(so):
    """Làm tròn đến đồng, từ 0,5 làm tròn lên."""
    return int(Decimal(so).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def vnd(so):
    return f"{int(so):,}".replace(",", ".")


def doc_don(file):
    dong = pd.read_csv(file, dtype=str, encoding="utf-8-sig")
    for cot in COT_TIEN:
        dong[cot] = dong[cot].map(so_tien)
    dong["Số lượng"] = dong["Số lượng"].astype(int)
    dong["Ngày đặt"] = pd.to_datetime(dong["Ngày đặt"], format="%d/%m/%Y")
    lech = dong.groupby("Mã đơn hàng")[COT_CAP_DON].nunique().gt(1).any(axis=1)
    if lech.any():
        sys.exit(f"DỪNG: {lech.sum()} đơn có phí ship hoặc giảm giá khác nhau"
                 f" giữa các dòng, ví dụ {lech[lech].index[0]}")
    return dong


def ghep_gia_von(dong):
    gv = pd.read_excel(FILE_GIA_VON)[["Mã SKU", "Giá vốn"]]
    dong = dong.merge(gv, on="Mã SKU", how="left", validate="many_to_one")
    thieu = dong[dong["Giá vốn"].isna()]
    if len(thieu):
        print(f"DỪNG: {len(thieu)} dòng có mã SKU chưa có giá vốn:")
        for sku, n in thieu["Mã SKU"].value_counts().items():
            vi_du = thieu.loc[thieu["Mã SKU"] == sku, "Mã đơn hàng"].iloc[0]
            print(f"  {sku}: {n} dòng, ví dụ đơn {vi_du}")
        sys.exit(f"Bổ sung giá vốn vào {FILE_GIA_VON} rồi chạy lại.")
    dong["Giá vốn"] = dong["Giá vốn"].astype(int)
    dong["Tiền hàng"] = dong["Số lượng"] * dong["Đơn giá"]
    dong["Vốn dòng"] = dong["Số lượng"] * dong["Giá vốn"]
    return dong


def gom_theo_don(dong):
    cap_don = dong.groupby("Mã đơn hàng")[COT_CAP_DON].first()
    tong = dong.groupby("Mã đơn hàng")[["Tiền hàng", "Vốn dòng"]].sum()
    return cap_don.join(tong)


def tinh_mot_don(d):
    phi = PHI_KENH[d["Kênh bán"]]
    ship_di, ship_khach = int(d["Phí ship thực tế"]), int(d["Phí ship khách trả"])
    if d["Trạng thái"] == "Hoàn hàng":
        doanh_thu = phi_san = phi_tt = gia_von = 0
        ship_shop = lam_tron(ship_di * (1 + Decimal(PHI_HOAN_THEO_SHIP)))
    else:
        doanh_thu = int(d["Tiền hàng"]) - int(d["Giảm giá của shop"])
        phi_san = lam_tron(doanh_thu * Decimal(phi["hoa_hong"])) + phi["co_dinh"]
        phi_tt = lam_tron((doanh_thu + ship_khach) * Decimal(phi["thanh_toan"]))
        ship_shop = ship_di - ship_khach
        gia_von = int(d["Vốn dòng"])
    loi_nhuan = doanh_thu - phi_san - phi_tt - ship_shop - gia_von - BAO_BI
    return pd.Series({"Doanh thu": doanh_thu, "Phí sàn": phi_san,
                      "Phí thanh toán": phi_tt, "Ship shop chịu": ship_shop,
                      "Giá vốn": gia_von, "Bao bì": BAO_BI,
                      "Lợi nhuận": loi_nhuan})


def phan_bo_ve_san_pham(dong, kq):
    """Chia lợi nhuận mỗi đơn về từng dòng sản phẩm theo tỷ lệ tiền hàng.
    Cộng dồn rồi mới làm tròn, nên tổng các dòng đúng bằng lợi nhuận đơn."""
    dong = dong.join(kq[["Lợi nhuận"]], on="Mã đơn hàng")
    xong = dong["Trạng thái"] == "Hoàn thành"
    dong["Lãi gộp dòng"] = (dong["Tiền hàng"] - dong["Vốn dòng"]).where(xong, 0)
    theo_don = dong.groupby("Mã đơn hàng")
    phan_con = dong["Lợi nhuận"] - theo_don["Lãi gộp dòng"].transform("sum")
    ty_le = theo_don["Tiền hàng"].cumsum() / theo_don["Tiền hàng"].transform("sum")
    cong_don = (phan_con * ty_le).map(lam_tron)
    truoc = cong_don.groupby(dong["Mã đơn hàng"]).shift(fill_value=0)
    dong["Lợi nhuận dòng"] = dong["Lãi gộp dòng"] + cong_don - truoc
    return dong


COT_PHI = ["Doanh thu", "Phí sàn", "Phí thanh toán", "Ship shop chịu",
           "Giá vốn", "Bao bì", "Lợi nhuận"]


def bao_cao_kenh(kq):
    bang = kq.groupby("Kênh bán")[COT_PHI].sum()
    trang_thai = kq.groupby("Kênh bán")["Trạng thái"]
    bang.insert(0, "Đơn giao", trang_thai.apply(lambda s: (s == "Hoàn thành").sum()))
    bang.insert(1, "Đơn hoàn", trang_thai.apply(lambda s: (s == "Hoàn hàng").sum()))
    bang.loc["Tổng"] = bang.sum()
    bang["Biên lợi nhuận %"] = (bang["Lợi nhuận"] / bang["Doanh thu"] * 100).round(1)
    return bang.reset_index()


def bao_cao_san_pham(dong):
    khoa = ["Mã SKU", "Tên sản phẩm"]
    xong = dong[dong["Trạng thái"] == "Hoàn thành"].groupby(khoa)
    bang = dong.groupby(khoa)[["Lợi nhuận dòng"]].sum()
    bang.columns = ["Lợi nhuận"]
    for i, cot in enumerate(["Số lượng", "Tiền hàng"]):
        bang.insert(i, cot, xong[cot].sum().reindex(bang.index, fill_value=0))
    bang = bang.rename(columns={"Số lượng": "SL bán"})
    bang["Lợi nhuận/SP"] = (bang["Lợi nhuận"] / bang["SL bán"]).map(lam_tron)
    return bang.sort_values("Lợi nhuận/SP").reset_index()


def nguyen_nhan(r):
    if r["Trạng thái"] == "Hoàn hàng":
        return "Đơn hoàn: mất phí ship 2 chiều"
    if r["Ship shop chịu"] > r["Doanh thu"] - r["Giá vốn"]:
        return "Ship shop chịu lớn hơn lãi gộp"
    return "Phí sàn + ship + bao bì vượt lãi gộp"


def main():
    dong = doc_don(FILE_DON)
    print(f"Đọc {FILE_DON}: {len(dong)} dòng, {dong['Mã đơn hàng'].nunique()} đơn")
    print("Cột cấp đơn (ship, giảm giá) giống nhau trên mọi dòng của đơn: OK")
    ship_cong_thang = dong["Phí ship thực tế"].sum()
    dong = ghep_gia_von(dong)
    print(f"Ghép giá vốn: đủ {dong['Mã SKU'].nunique()} mã SKU")
    don = gom_theo_don(dong)
    print(f"Phí ship thực tế, cộng thẳng cột : {vnd(ship_cong_thang):>11} đồng")
    print(f"Phí ship thực tế, 1 lần mỗi đơn  : "
          f"{vnd(don['Phí ship thực tế'].sum()):>11} đồng")

    huy = don["Trạng thái"] == "Đã hủy"
    don, dong = don[~huy], dong[dong["Trạng thái"] != "Đã hủy"]
    kq = don.join(don.apply(tinh_mot_don, axis=1))
    so_hoan = (kq["Trạng thái"] == "Hoàn hàng").sum()
    print(f"Bỏ {huy.sum()} đơn đã hủy; tính {len(kq)} đơn "
          f"({len(kq) - so_hoan} giao thành công, {so_hoan} hoàn)")

    kenh = bao_cao_kenh(kq)
    print("Kênh       Đơn giao    Doanh thu   Lợi nhuận   Biên")
    for _, r in kenh.iterrows():
        bien = f"{r['Biên lợi nhuận %']:.1f}".replace(".", ",")
        print(f"{r['Kênh bán']:<10}{int(r['Đơn giao']):>9}"
              f"{vnd(r['Doanh thu']):>13}{vnd(r['Lợi nhuận']):>12}{bien:>6}%")
    tong = kenh.iloc[-1]
    lai_tuong = tong["Doanh thu"] - tong["Giá vốn"]
    print(f"Lãi tưởng (doanh thu trừ giá vốn): {vnd(lai_tuong):>11} đồng")
    print(f"Lợi nhuận thật sau mọi khoản phí : {vnd(tong['Lợi nhuận']):>11} đồng")

    lo = kq[kq["Lợi nhuận"] < 0].copy()
    lo["Nguyên nhân"] = lo.apply(nguyen_nhan, axis=1)
    print(f"Đơn lỗ: {len(lo)} đơn, tổng lỗ {vnd(-lo['Lợi nhuận'].sum())} đồng")
    for ly_do, n in lo["Nguyên nhân"].value_counts().items():
        print(f"  {ly_do:<38}{n:>4} đơn")

    dong = phan_bo_ve_san_pham(dong, kq)
    sp = bao_cao_san_pham(dong)
    khop = "khớp" if sp["Lợi nhuận"].sum() == tong["Lợi nhuận"] else "LỆCH"
    print(f"Kiểm tra chéo: cộng lợi nhuận {len(sp)} sản phẩm = "
          f"{vnd(sp['Lợi nhuận'].sum())} đồng ({khop})")
    ghi_excel(FILE_KQ, kenh, kq, sp, lo)
    print(f"Đã ghi {FILE_KQ}")


if __name__ == "__main__":
    main()
