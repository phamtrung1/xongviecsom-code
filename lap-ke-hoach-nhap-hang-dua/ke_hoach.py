"""Các hàm tính kế hoạch nhập hàng: tốc độ bán, hạn đặt hàng, số lượng đặt."""
import math
from datetime import timedelta

import pandas as pd

import quy_dinh as q

CAC_COT_SAN_PHAM = ["Mã SP", "Tên sản phẩm", "Tồn kho", "Đang về",
                    "Giao hàng (ngày)", "Lô nhập", "Giá vốn"]


def so_vn(n):
    """1250000 -> '1.250.000'."""
    return f"{n:,.0f}".replace(",", ".")


def thap_phan(x, k=1):
    """4.5 -> '4,5' (dấu phẩy thập phân kiểu Việt Nam)."""
    return f"{x:.{k}f}".replace(".", ",")


def khoa_ma(ma):
    """' sp-03 ' -> 'SP-03': bỏ dấu cách thừa, viết hoa."""
    return str(ma).strip().upper().replace(" ", "")


def doc_don_hang(duong_dan):
    """Đọc đơn hàng, bỏ đơn hủy, chuẩn hóa mã sản phẩm và ngày."""
    bang = pd.read_csv(duong_dan, dtype=str)
    la = set(bang["Trạng thái"]) - {"Hoàn thành", "Đã hủy"}
    if la:
        raise ValueError(f"Trạng thái đơn lạ: {sorted(la)}")
    tong = len(bang)
    ma_goc = bang["Mã SP"]
    bang["Mã SP"] = ma_goc.map(khoa_ma)
    so_ma_sua = int((bang["Mã SP"] != ma_goc).sum())   # đếm trên mọi dòng
    bang = bang[bang["Trạng thái"] == "Hoàn thành"].copy()
    bang["Ngày"] = pd.to_datetime(bang["Ngày"], format="%d/%m/%Y")
    bang["SL"] = bang["SL"].astype(int)
    return bang, {"tong": tong, "huy": tong - len(bang), "ma_sua": so_ma_sua}


def doc_san_pham(duong_dan):
    """Đọc bảng sản phẩm. Trả về (bảng, danh sách lỗi) thay vì đoán số."""
    bang = pd.read_csv(duong_dan, dtype=str)
    thieu = [c for c in CAC_COT_SAN_PHAM if c not in bang.columns]
    if thieu:
        return bang, [f"Thiếu cột: {', '.join(thieu)}"]
    bang["Mã SP"] = bang["Mã SP"].map(khoa_ma)
    loi = []
    for c in CAC_COT_SAN_PHAM[2:]:
        so = pd.to_numeric(bang[c], errors="coerce")
        for i in bang.index[so.isna()]:
            loi.append(f"{bang.at[i, 'Mã SP']}: cột '{c}' trống hoặc không "
                       f"phải số")
        bang[c] = so
    for c in ("Giao hàng (ngày)", "Lô nhập"):
        for i in bang.index[bang[c] <= 0]:
            loi.append(f"{bang.at[i, 'Mã SP']}: cột '{c}' phải lớn hơn 0")
    return bang, loi


def toc_do_ban(don, ma, ngay_chot, het_hang=(), loai_tru=(),
               so_ngay=q.SO_NGAY_TINH):
    """Số cái bán mỗi ngày trong `so_ngay` ngày gần nhất.

    Bỏ khỏi cả tử số lẫn mẫu số các ngày hết hàng của sản phẩm này và
    các ngày khuyến mãi. Trả về (cái/ngày, số ngày dùng, tổng số cái).
    """
    cua_so = pd.date_range(end=ngay_chot, periods=so_ngay)
    bo = set(pd.to_datetime(list(het_hang))) | set(
        pd.to_datetime(list(loai_tru)))
    ngay_dung = [d for d in cua_so if d not in bo]
    if not ngay_dung:
        return 0.0, 0, 0
    ban = don[don["Mã SP"] == ma].groupby("Ngày")["SL"].sum()
    ban = ban.reindex(ngay_dung, fill_value=0)
    return ban.sum() / len(ngay_dung), len(ngay_dung), int(ban.sum())


def tinh_mot_san_pham(ton, dang_ve, giao, lo, toc_do, ngay_chot,
                      tinh_dang_ve=True):
    """Tính số ngày còn bán, hạn đặt hàng, trạng thái và số lượng cần đặt."""
    co_san = ton + (dang_ve if tinh_dang_ve else 0)
    han = giao + q.NGAY_DU_PHONG          # từ lúc đặt đến lúc có hàng + dự phòng
    if toc_do <= 0:
        return {"co_san": co_san, "con_ban": None, "han_dat": None,
                "tre": 0, "trang_thai": "Không bán", "sl_dat": 0}
    con_ban = co_san / toc_do
    han_dat = ngay_chot + timedelta(days=math.floor(con_ban - han))
    tre = max(0, (ngay_chot - han_dat).days)
    if con_ban <= han:
        trang_thai = "Đặt ngay"
    elif con_ban <= han + q.NGAY_CANH_BAO_THEM:
        trang_thai = "Sắp tới hạn"
    elif con_ban > q.NGAY_TON_NHIEU:
        trang_thai = "Tồn nhiều"
    else:
        trang_thai = "Ổn"
    sl_dat = 0
    if trang_thai == "Đặt ngay":
        can_co = math.ceil(toc_do * (han + q.NGAY_PHU_THEM))
        thieu = max(0, can_co - co_san)
        sl_dat = math.ceil(thieu / lo) * lo    # làm tròn lên theo lô nhập
    return {"co_san": co_san, "con_ban": con_ban, "han_dat": han_dat,
            "tre": tre, "trang_thai": trang_thai, "sl_dat": int(sl_dat)}
