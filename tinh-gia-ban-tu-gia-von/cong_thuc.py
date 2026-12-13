"""Tính giá bán tối thiểu từ giá vốn để còn đúng biên lợi nhuận mong muốn
sau mọi khoản phí sàn. Chạy thử: python cong_thuc.py 100000 1250000"""
import math
import sys
from decimal import ROUND_HALF_UP, Decimal as D

from phi_san import BIEN_MAC_DINH, CHI_PHI_SHOP, LAM_TRON, SAN, THUE_KHAU_TRU


def ty_le_phi(san):
    """Tổng các khoản tính theo % giá bán, gồm cả thuế khấu trừ."""
    return sum(SAN[san]["phi_phan_tram"].values()) + THUE_KHAU_TRU


def phi_co_dinh(san):
    """Các khoản cố định cho mỗi đơn: phí sàn + chi phí của shop."""
    return sum(SAN[san]["phi_co_dinh"].values()) + sum(CHI_PHI_SHOP.values())


def gia_ban_toi_thieu(gia_von, bien, san):
    """Giải: giá x (1 - tổng % phí - biên) = giá vốn + phí cố định."""
    phan_tram = SAN[san]["phi_phan_tram"]
    tl, co_dinh, cham_tran = ty_le_phi(san), phi_co_dinh(san), []
    while True:
        mau = 1 - tl - bien
        if mau <= 0:
            raise ValueError(f"không thể đạt biên {pt(bien, 0)}: phí đã "
                             f"chiếm {pt(tl)} giá bán")
        gia = (gia_von + co_dinh) / mau
        vuot = [t for t, tran in SAN[san]["tran_phi"].items()
                if t not in cham_tran and gia * phan_tram[t] > tran]
        if not vuot:
            break
        for t in vuot:                 # chạm trần: phí này thành cố định
            tl -= phan_tram[t]
            co_dinh += SAN[san]["tran_phi"][t]
            cham_tran.append(t)
    return math.ceil(gia / LAM_TRON) * LAM_TRON, cham_tran


def boc_tach(gia, gia_von, san):
    """Tách một giá bán thành từng khoản: tiền đi đâu, lãi còn bao nhiêu."""
    gia, dong = D(gia), {"Giá vốn": D(gia_von)}
    for ten, tl in SAN[san]["phi_phan_tram"].items():
        tien = (gia * tl).quantize(D(1), ROUND_HALF_UP)
        tran = SAN[san]["tran_phi"].get(ten)
        dong[ten] = min(tien, tran) if tran else tien
    dong["Thuế khấu trừ"] = (gia * THUE_KHAU_TRU).quantize(D(1), ROUND_HALF_UP)
    dong.update(SAN[san]["phi_co_dinh"])
    dong.update(CHI_PHI_SHOP)
    loi = gia - sum(dong.values())
    return dong, loi, loi / gia


def so(x):
    """1234567 -> '1.234.567' (kiểu Việt Nam)."""
    return f"{x:,.0f}".replace(",", ".")


def pt(x, le=1):
    """0.2016 -> '20,2%'."""
    chu = f"{x * 100:,.{le}f}"
    return chu.replace(",", "_").replace(".", ",").replace("_", ".") + "%"


if __name__ == "__main__":
    print(f"Biên mong muốn: {pt(BIEN_MAC_DINH, 0)} trên giá bán")
    for san in SAN:
        mau = 1 - ty_le_phi(san) - BIEN_MAC_DINH
        print(f"{san}: phí {pt(ty_le_phi(san))} giá bán + "
              f"{so(phi_co_dinh(san))} đ/đơn -> giá = (vốn + "
              f"{so(phi_co_dinh(san))}) / {str(mau).replace('.', ',')}")
    for gv in map(int, sys.argv[1:]):
        print(f"Giá vốn {so(gv)} đ:")
        for san in SAN:
            gia, tran = gia_ban_toi_thieu(gv, BIEN_MAC_DINH, san)
            _, loi, bien = boc_tach(gia, gv, san)
            ghi = f"  (chạm trần {', '.join(tran)})" if tran else ""
            print(f"  {san}: bán {so(gia):>9} đ  lãi {so(loi):>7} đ  "
                  f"biên {pt(bien)}{ghi}")
            if tran:                   # so sánh: nếu quên mất mức trần
                mau = 1 - ty_le_phi(san) - BIEN_MAC_DINH
                bo_qua = (gv + phi_co_dinh(san)) / mau
                print(f"         nếu bỏ qua trần phí: bán "
                      f"{so(math.ceil(bo_qua / LAM_TRON) * LAM_TRON)} đ")
