"""Tính lãi lỗ cho từng đơn hàng, rồi chia về từng dòng sản phẩm."""
from gia_dinh import PHI_TRA_HANG, TY_LE_PHI


def chia(tong, trong_so):
    """Chia số nguyên đồng theo tỷ lệ, dòng cuối nhận phần dư: tổng luôn khớp."""
    phan, da_chia = [], 0
    for i, ts in enumerate(trong_so):
        if i == len(trong_so) - 1:
            p = tong - da_chia
        else:
            p = round(tong * ts / sum(trong_so))
        phan.append(p)
        da_chia += p
    return phan


def tinh_don(dong, gia_von):
    """dong: các dòng sản phẩm của MỘT đơn. Voucher, phí ship chỉ tính 1 lần."""
    d0 = dong[0]
    dt = [d["sl"] * d["gia_ban"] for d in dong]
    hoan = d0["trang_thai"] == "hoan_thanh"
    ra = [dict(dt_hang=x if hoan else 0, voucher=0, thuc_thu=0, phi_san=0,
               gia_von=0, ship=0) for x in dt]
    if hoan:
        voucher = chia(d0["voucher"], dt)
        ship = chia(d0["ship_shop"], dt)
        for r, d, v, s in zip(ra, dong, voucher, ship):
            r["voucher"], r["ship"] = v, s
            r["thuc_thu"] = r["dt_hang"] - v
            r["phi_san"] = round(r["thuc_thu"] * TY_LE_PHI)
            r["gia_von"] = d["sl"] * gia_von[d["sku"]]
    elif d0["trang_thai"] == "tra_hang":        # hàng về kho, tiền hoàn lại
        for r, s in zip(ra, chia(d0["ship_shop"] + PHI_TRA_HANG, dt)):
            r["ship"] = s
    for r in ra:
        r["lai"] = r["thuc_thu"] - r["phi_san"] - r["gia_von"] - r["ship"]
    return ra
