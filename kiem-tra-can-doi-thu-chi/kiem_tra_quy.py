"""Kiểm tra sổ quỹ tiền mặt: tồn quỹ từng ngày, ngày âm quỹ, đối chiếu kiểm kê.

Dùng: python kiem_tra_quy.py [du_lieu/so_quy_T11_2026.csv]
"""
import os
import sys
from collections import Counter

import pandas as pd

import quy_dinh as qd
from xuat_excel import ghi_excel

TT, TC = qd.TIEN_TO_THU, qd.TIEN_TO_CHI


def so(x):                                       # 1250000 -> "1.250.000"
    return f"{int(x):,}".replace(",", ".")


def doc_so_quy(duong_dan):
    bang = pd.read_csv(duong_dan, dtype=str, keep_default_na=False)
    thieu = [c for c in qd.COT.values() if c not in bang.columns]
    if thieu:
        sys.exit(f"Thiếu cột: {', '.join(thieu)}. Sửa COT trong quy_dinh.py.")
    bang = bang.rename(columns={v: k for k, v in qd.COT.items()})
    bang["dong"] = bang.index + 2                # số dòng trong file
    bang["ngay"] = pd.to_datetime(bang["ngay"], format=qd.DINH_DANG_NGAY,
                                  errors="coerce")
    if bang["ngay"].isna().any():
        sys.exit(f"Lỗi: {bang['ngay'].isna().sum()} ô ngày sai định dạng.")
    for cot in ("thu", "chi"):
        tien = pd.to_numeric(bang[cot].str.strip().replace("", "0"),
                             errors="coerce")
        sai = tien.isna() | (tien < 0) | (tien % 1 != 0)
        if sai.any():
            dau = bang[sai].iloc[0]
            sys.exit(
                f'Lỗi: cột "{qd.COT[cot]}" có {so(sai.sum())}/{so(len(bang))} '
                f"ô không phải số nguyên.\nVí dụ dòng {dau['dong']}: "
                f"'{dau[cot]}'.\nGõ số liền, không dấu chấm, hoặc đổi cột "
                "sang dạng Số.\nScript dừng, không đoán dấu chấm là phân "
                "cách nghìn hay thập phân.")
        bang[cot] = tien.astype("int64")
    return bang


def kiem_tra_dong(bang):
    """Danh sách vấn đề cần người xem. Chỉ ghi lại, không sửa dữ liệu."""
    vd, dong_dau = [], {}

    def them(dong, ngay, so_ct, loai, noi_dung):
        vd.append({"Dòng": dong, "Ngày": ngay, "Số chứng từ": so_ct,
                   "Loại": loai, "Vấn đề": noi_dung})

    for r in bang.itertuples():
        ngay = r.ngay.strftime("%d/%m/%Y")
        ca = (r.dong, ngay, r.so_ct)
        if not qd.KY_DAU <= r.ngay.date() <= qd.KY_CUOI:
            them(*ca, "Ngoài kỳ", "Ngày nằm ngoài kỳ kiểm tra")
        if r.so_ct in dong_dau:
            them(*ca, "Trùng số", f"Trùng số, đã ghi ở dòng {dong_dau[r.so_ct]}"
                 f" ({so(r.thu + r.chi)} đồng)")
        dong_dau.setdefault(r.so_ct, r.dong)
        if r.thu == 0 and r.chi == 0:
            them(*ca, "Không có tiền", "Không có số tiền ở cả hai cột")
        elif r.so_ct.startswith(TT) and r.chi > 0:
            them(*ca, "Sai cột", f"Phiếu thu nhưng {so(r.chi)} nằm ở cột Chi")
        elif r.so_ct.startswith(TC) and r.thu > 0:
            them(*ca, "Sai cột", f"Phiếu chi nhưng {so(r.thu)} nằm ở cột Thu")
    for tt in (TT, TC):                          # đứt số trong dãy chứng từ
        so_ct = bang.so_ct[bang.so_ct.str.fullmatch(tt + r"\d+")]
        n = so_ct.str[len(tt):].astype(int)
        for k in sorted(set(range(n.min(), n.max() + 1)) - set(n)):
            them("", "", f"{tt}{k:03d}", "Đứt số",
                 f"Thiếu số trong dãy {tt}{n.min():03d}-{tt}{n.max():03d}")
    return pd.DataFrame(vd)


def tinh_ton(bang):
    """Tồn quỹ sau từng dòng, theo thứ tự ghi sổ trong ngày."""
    ky = bang.ngay.dt.date
    b = bang[(ky >= qd.KY_DAU) & (ky <= qd.KY_CUOI)]       # chỉ lấy dòng trong kỳ
    b = b.sort_values("ngay", kind="stable").copy()        # giữ thứ tự ghi sổ
    b["so_du"] = qd.TON_DAU_KY + (b["thu"] - b["chi"]).cumsum()
    return b


def theo_ngay(b):
    g = b.groupby("ngay")
    ng = pd.DataFrame({"Thu": g["thu"].sum(), "Chi": g["chi"].sum(),
                       "Tồn cuối ngày": g["so_du"].last(),
                       "Tồn thấp nhất": g["so_du"].min()}).reset_index()
    ng["Tồn đầu ngày"] = ng["Tồn cuối ngày"] - ng["Thu"] + ng["Chi"]
    ng["Tình trạng"] = ""
    ng.loc[ng["Tồn thấp nhất"] < 0, "Tình trạng"] = "Âm trong ngày"
    ng.loc[ng["Tồn cuối ngày"] < 0, "Tình trạng"] = "Âm cuối ngày"
    return ng


def ngay_am(b, ng):
    """Với mỗi ngày tồn xuống dưới 0: dòng làm quỹ từ không âm thành âm."""
    truoc = b["so_du"] - b["thu"] + b["chi"]     # tồn ngay trước dòng này
    cat = b[(b.so_du < 0) & (truoc >= 0)]        # dòng làm quỹ tụt xuống dưới 0
    kq = []
    for _, r in ng[ng["Tồn thấp nhất"] < 0].iterrows():
        dong = cat[cat.ngay == r["ngay"]]
        ct = (f"{dong.so_ct.iloc[0]} chi {so(dong.chi.iloc[0])}"
              if len(dong) else "Âm kéo từ ngày trước")
        kq.append({"Ngày": r["ngay"].strftime("%d/%m/%Y"),
                   "Loại": r["Tình trạng"],
                   "Tồn thấp nhất": r["Tồn thấp nhất"],
                   "Quỹ thiếu": -r["Tồn thấp nhất"],
                   "Chứng từ làm âm": ct})
    return pd.DataFrame(kq)


def doi_chieu(ng):
    if not os.path.exists(qd.FILE_KIEM_KE):
        return pd.DataFrame()
    kk = pd.read_csv(qd.FILE_KIEM_KE, dtype=str)
    kq = []
    for ngay, thuc in zip(kk[qd.COT_KIEM_KE[0]], kk[qd.COT_KIEM_KE[1]]):
        d = pd.to_datetime(ngay, format=qd.DINH_DANG_NGAY)
        truoc = ng[ng.ngay <= d]         # các ngày có ghi sổ tới ngày đếm
        sach = truoc["Tồn cuối ngày"].iloc[-1] if len(truoc) else qd.TON_DAU_KY
        lech = int(thuc) - int(sach)
        kq.append({"Ngày": ngay, "Theo sổ": sach, "Thực đếm": int(thuc),
                   "Chênh lệch": lech,
                   "Kết luận": "Khớp" if lech == 0 else
                   ("Thừa quỹ" if lech > 0 else "Thiếu quỹ")})
    return pd.DataFrame(kq)


def main(duong_dan):
    bang = doc_so_quy(duong_dan)
    print(f"Đọc {duong_dan}: {so(len(bang))} dòng")
    print(f"Kỳ {qd.KY_DAU:%d/%m/%Y} - {qd.KY_CUOI:%d/%m/%Y}, "
          f"tồn đầu kỳ {so(qd.TON_DAU_KY)} đồng")

    loi = kiem_tra_dong(bang)
    print(f"1. Kiểm tra dữ liệu: {len(loi)} vấn đề (chưa sửa gì)")
    for loai, n in Counter(loi["Loại"]).items():
        print(f"   {loai:<16}{n:>3}")

    b = tinh_ton(bang)
    ng = theo_ngay(b)
    thu, chi = b["thu"].sum(), b["chi"].sum()
    cuoi = b["so_du"].iloc[-1]
    print(f"2. Tồn quỹ: {len(b)} dòng trong kỳ, {len(ng)} ngày có ghi sổ")
    print(f"   Tổng thu   {so(thu):>14} đồng")
    print(f"   Tổng chi   {so(chi):>14} đồng")
    print(f"   Tồn cuối   {so(cuoi):>14} đồng")
    ok = qd.TON_DAU_KY + thu - chi == cuoi
    print("   Soát chéo đầu + thu - chi = cuối:", "khớp" if ok else "LỆCH")

    am = ngay_am(b, ng)
    cuoi_am = (ng["Tình trạng"] == "Âm cuối ngày").sum()
    trong_am = (ng["Tình trạng"] == "Âm trong ngày").sum()
    print(f"3. Ngày âm quỹ: {len(am)} ngày "
          f"({cuoi_am} âm cuối ngày, {trong_am} âm trong ngày)")
    for _, r in am.iterrows():
        print(f"   {r['Ngày'][:5]} {r['Loại']:<13}{so(r['Tồn thấp nhất']):>13}"
              f"  {r['Chứng từ làm âm']}")

    kk = doi_chieu(ng)
    print(f"4. Đối chiếu kiểm kê: {len(kk)} lần đếm")
    for _, r in kk.iterrows():
        print(f"   {r['Ngày'][:5]} sổ {so(r['Theo sổ']):>12} "
              f"thực {so(r['Thực đếm']):>12} "
              f"{r['Kết luận']} {so(abs(r['Chênh lệch']))}")

    ng_xuat = ng.assign(Ngày=ng["ngay"].dt.strftime("%d/%m/%Y"))[
        ["Ngày", "Tồn đầu ngày", "Thu", "Chi", "Tồn cuối ngày",
         "Tồn thấp nhất", "Tình trạng"]]
    ghi_excel("ton_quy_T11_2026.xlsx", {
        "Theo ngày": ng_xuat, "Ngày âm quỹ": am,
        "Cần kiểm tra": loi.drop(columns="Loại").assign(**{"Xác nhận": ""}),
        "Kiểm kê": kk})
    print("Đã ghi ton_quy_T11_2026.xlsx (4 sheet)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "du_lieu/so_quy_T11_2026.csv")
