"""Lập sổ chi tiết công nợ từng khách hàng từ danh sách giao dịch."""
import re
import sys

import pandas as pd

import quy_dinh as q
from xuat_excel import ghi_excel

FILE_GD = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/giao_dich_T11_2026.csv"
FILE_DAU = "du_lieu/so_du_dau_ky.csv"
FILE_RA = "so_chi_tiet_cong_no_T11_2026.xlsx"
so = lambda x: f"{int(x):,}".replace(",", ".")


def dung(*dong):
    print("DỪNG:", *dong, sep="\n  ")
    sys.exit(1)


def doc_csv(duong_dan, cot_can):
    bang = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig",
                       keep_default_na=False)
    thieu = [c for c in cot_can if c not in bang.columns]
    if thieu:
        dung(f"File {duong_dan} thiếu cột: {', '.join(thieu)}")
    return bang


def doc_tien(chuoi, ten_cot):
    """Đổi '12.500.000' thành số nguyên; dừng nếu có ô không đọc được."""
    sach = chuoi.str.strip()
    loi = ~sach.str.fullmatch(r"\d{1,3}(\.\d{3})*|\d+")
    if loi.any():
        dung(f"{loi.sum()} ô cột {ten_cot} không đọc được, ví dụ dòng "
             f"{loi.idxmax() + 2}: '{sach[loi].iloc[0]}'",
             "Định dạng cần có: 12.500.000 (dấu chấm ngăn hàng nghìn)")
    return sach.str.replace(".", "", regex=False).astype("int64")


def doc_giao_dich(duong_dan):
    gd = doc_csv(duong_dan, q.COT_GIAO_DICH)
    gd["Tiền"] = doc_tien(gd["Số tiền"], "Số tiền")
    gd["Ngày"] = pd.to_datetime(gd["Ngày"], format=q.DINH_DANG_NGAY,
                                errors="coerce")
    if gd["Ngày"].isna().any():
        dung(f"{gd['Ngày'].isna().sum()} ngày sai định dạng {q.DINH_DANG_NGAY}")
    ma_goc = gd["Mã KH"]
    gd["Mã KH"] = ma_goc.str.strip().str.upper()
    return gd, int((ma_goc != gd["Mã KH"]).sum())


def doc_dau_ky():
    dk = doc_csv(FILE_DAU, q.COT_DAU_KY).set_index("Mã KH")
    dk["Dư đầu"] = (doc_tien(dk["Dư nợ đầu kỳ"], "Dư nợ đầu kỳ")
                    - doc_tien(dk["Dư có đầu kỳ"], "Dư có đầu kỳ"))
    return dk


def loc_giao_dich(gd, dk):
    """Tách dòng dùng được và dòng cần người xem; mỗi dòng chỉ một lý do."""
    tu = pd.to_datetime(q.KY_TU, format=q.DINH_DANG_NGAY)
    den = pd.to_datetime(q.KY_DEN, format=q.DINH_DANG_NGAY)
    khoa = ["Số chứng từ", "Mã KH", "Loại giao dịch", "Tiền"]
    ly_do = pd.Series("", index=gd.index)
    ly_do[gd.duplicated(khoa)] = "Trùng chứng từ (đã bỏ bản sau)"
    ly_do[(ly_do == "") & ((gd["Ngày"] < tu) | (gd["Ngày"] > den))] = "Ngoài kỳ"
    ly_do[(ly_do == "") & ~gd["Mã KH"].isin(dk.index)] = "Mã khách không có"
    loai_ok = q.LOAI_NO + q.LOAI_CO
    ly_do[(ly_do == "") & ~gd["Loại giao dịch"].isin(loai_ok)] = "Loại lạ"
    return gd[ly_do == ""].copy(), gd[ly_do != ""].assign(**{"Lý do": ly_do})


def lap_so(gd, ma, dau):
    """Sổ một khách: dòng đầu là số dư đầu kỳ, sau đó cộng dồn số dư."""
    g = gd[gd["Mã KH"] == ma].sort_values(["Ngày", "Số chứng từ"], kind="stable")
    no = g["Tiền"].where(g["Loại giao dịch"].isin(q.LOAI_NO), 0)
    co = g["Tiền"].where(g["Loại giao dịch"].isin(q.LOAI_CO), 0)
    du = dau + (no - co).cumsum()
    so_ct = pd.DataFrame({
        "Ngày": g["Ngày"], "Số chứng từ": g["Số chứng từ"],
        "Diễn giải": g["Diễn giải"], "Phát sinh nợ": no, "Phát sinh có": co,
        "Dư nợ": du.clip(lower=0), "Dư có": (-du).clip(lower=0)})
    dong_dau = pd.DataFrame([{
        "Ngày": None, "Số chứng từ": "", "Diễn giải": "Số dư đầu kỳ",
        "Phát sinh nợ": 0, "Phát sinh có": 0,
        "Dư nợ": max(dau, 0), "Dư có": max(-dau, 0)}])
    return pd.concat([dong_dau, so_ct], ignore_index=True)


def tong_hop(cac_so, dk):
    dong = []
    for ma, s in cac_so.items():
        d = dk.loc[ma, "Dư đầu"]
        cuoi = s["Dư nợ"].iloc[-1] - s["Dư có"].iloc[-1]
        dong.append({
            "Mã KH": ma, "Tên khách hàng": dk.loc[ma, "Tên khách hàng"],
            "Dư nợ đầu kỳ": max(d, 0), "Dư có đầu kỳ": max(-d, 0),
            "Phát sinh nợ": s["Phát sinh nợ"].sum(),
            "Phát sinh có": s["Phát sinh có"].sum(),
            "Dư nợ cuối kỳ": max(cuoi, 0), "Dư có cuối kỳ": max(-cuoi, 0),
            "Số dòng": len(s) - 1})
    return pd.DataFrame(dong)


if __name__ == "__main__":
    print(f"Quy định: kỳ {q.KY_TU} đến {q.KY_DEN}, tài khoản {q.TAI_KHOAN}")
    print(f"  Ghi Nợ: {', '.join(q.LOAI_NO)}")
    print(f"  Ghi Có: {', '.join(q.LOAI_CO)}")
    dk = doc_dau_ky()
    gd, so_ma_sua = doc_giao_dich(FILE_GD)
    print(f"Đọc {len(gd)} dòng giao dịch của {len(dk)} khách hàng")
    print(f"Chuẩn hóa mã khách: sửa {so_ma_sua} dòng (viết hoa, bỏ dấu cách)")
    dung_duoc, can_kiem = loc_giao_dich(gd, dk)
    dem = can_kiem["Lý do"].value_counts()
    print(f"Dùng được {len(dung_duoc)} dòng, chuyển sang kiểm tra "
          f"{len(can_kiem)} dòng:")
    for ly_do, n in dem.items():
        print(f"  {ly_do:<32}{n:>3} dòng")

    cac_so = {ma: lap_so(dung_duoc, ma, dk.loc[ma, "Dư đầu"])
              for ma in dk.index}
    th = tong_hop(cac_so, dk)

    # Đối chiếu: tính lại số dư cuối bằng cách khác (cộng thẳng, không cộng dồn)
    ps = dung_duoc.assign(dau=dung_duoc["Loại giao dịch"].isin(q.LOAI_NO)
                          .map({True: 1, False: -1}) * dung_duoc["Tiền"])
    cuoi_2 = dk["Dư đầu"] + ps.groupby("Mã KH")["dau"].sum().reindex(
        dk.index, fill_value=0)
    cuoi_1 = th.set_index("Mã KH").eval("`Dư nợ cuối kỳ` - `Dư có cuối kỳ`")
    lech = (cuoi_1 - cuoi_2).abs().sum()
    print(f"Đối chiếu số dư cuối kỳ hai cách: lệch {so(lech)} đồng")
    if lech != 0:
        dung("Số dư cuối kỳ hai cách không khớp, không xuất file.")
    tong_no = th["Dư nợ cuối kỳ"].sum()
    tong_co = th["Dư có cuối kỳ"].sum()
    print(f"Tổng dư đầu kỳ (nợ - có): {so(dk['Dư đầu'].sum())} đồng")
    print(f"Phát sinh nợ {so(th['Phát sinh nợ'].sum())}, "
          f"phát sinh có {so(th['Phát sinh có'].sum())} đồng")
    print(f"Tổng dư nợ cuối kỳ  : {so(tong_no)} đồng")
    print(f"Tổng dư có cuối kỳ  : {so(tong_co)} đồng "
          f"({(th['Dư có cuối kỳ'] > 0).sum()} khách)")
    print(f"Công thức: dư đầu + nợ - có = {so(tong_no - tong_co)} đồng")

    ghi_chu = [
        f"Sổ chi tiết công nợ phải thu TK {q.TAI_KHOAN}, kỳ {q.KY_TU} đến "
        f"{q.KY_DEN}. Dữ liệu giả lập.",
        f"File giao dịch: {FILE_GD}; số dư đầu kỳ: {FILE_DAU}.",
        f"Ghi Nợ: {', '.join(q.LOAI_NO)}. Ghi Có: {', '.join(q.LOAI_CO)}.",
        "Dòng trùng, ngoài kỳ, mã khách lạ, loại lạ: xem sheet Cần kiểm tra.",
        "Bố cục sổ gần giống mẫu sổ chi tiết; sửa theo mẫu công ty bạn dùng.",
    ]
    can_kiem_xuat = can_kiem[["Ngày", "Số chứng từ", "Mã KH", "Loại giao dịch",
                              "Diễn giải", "Tiền", "Lý do"]]
    can_kiem_xuat = can_kiem_xuat.rename(columns={"Tiền": "Số tiền"})
    ghi_excel(FILE_RA, th, dk, cac_so, can_kiem_xuat, ghi_chu)
    print(f"Đã ghi {FILE_RA}")
    print(f"  {len(cac_so)} sổ chi tiết + 3 sheet: Tổng hợp, "
          "Cần kiểm tra, Ghi chú")
