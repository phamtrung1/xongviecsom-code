"""Doanh thu theo ngày, tuần, tháng và so với cùng kỳ, từ file đơn hàng.

Chạy:  python doanh_thu.py [file] [--den dd/mm/yyyy]
"""
import argparse
import sys

import pandas as pd

import quy_dinh as qd
from xuat_excel import ghi_excel

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy",
       "Chủ nhật"]
CUOI_THANG = pd.offsets.MonthEnd(0)


def so(x):                       # in số kiểu Việt Nam: 1234567 -> 1.234.567
    return f"{x:,.0f}".replace(",", ".")


def pt(a, b):                    # tỉ lệ thay đổi, in kiểu +12,4%
    return "không có" if not b else f"{(a / b - 1) * 100:+.1f}%".replace(".", ",")


# 1. ĐỌC FILE VÀ KIỂM TRA
def doc_file(duong_dan):
    df = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
    thieu = [c for c in qd.COT if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: file thiếu cột {thieu}. Sửa mục COT trong quy_dinh.py")
    df = df.rename(columns=qd.COT)[list(qd.COT.values())]
    goc = df.copy()
    df["luc"] = pd.to_datetime(df["luc"], format=qd.DINH_DANG_NGAY, errors="coerce")
    df["tien"] = pd.to_numeric(df["tien"], errors="coerce")
    for cot, ten in (("luc", "ngày đặt"), ("tien", "tiền hàng")):
        sai = goc[df[cot].isna()]
        if len(sai):
            sys.exit(f"LỖI: {so(len(sai))}/{so(len(df))} dòng sai cột {ten}, "
                     f"ví dụ '{sai[cot].iloc[0]}' (đơn {sai['ma'].iloc[0]}).\n"
                     "Hãy xuất lại file dạng số thuần (không dấu chấm, "
                     "không chữ 'đ'),\nhoặc sửa DINH_DANG_NGAY trong "
                     "quy_dinh.py nếu lỗi nằm ở ngày.")
    if (df["tien"] <= 0).any():
        sys.exit("LỖI: có đơn tiền hàng bằng 0 hoặc âm, cần xem lại file.")
    return df


# 2. LÀM SẠCH: BỎ DÒNG TRÙNG, KIỂM TRA TRẠNG THÁI
def lam_sach(df):
    n_goc = len(df)
    df = df.drop_duplicates("ma", keep="last")
    la = set(df["trang_thai"]) - set(qd.TRANG_THAI_BIET)
    if la:
        sys.exit(f"LỖI: trạng thái chưa khai báo: {sorted(la)}. "
                 "Thêm vào quy_dinh.py rồi chạy lại.")
    return df, n_goc - len(df)


# 3. DOANH THU TỪNG NGÀY, ĐỦ MỌI NGÀY TRONG LỊCH
def theo_ngay(df):
    d = df[df["trang_thai"].isin(qd.TINH_DOANH_THU)]
    g = d.groupby(d["luc"].dt.normalize()).agg(
        don=("ma", "size"), doanh_thu=("tien", "sum"))
    lich = pd.date_range(df["luc"].min().normalize(),
                         df["luc"].max().normalize(), freq="D")
    return g.reindex(lich, fill_value=0)         # ngày không có đơn = 0


def gom(ngay, tan_so):           # gom theo tuần (thứ Hai) hoặc tháng
    return ngay.resample(tan_so, closed="left", label="left").agg(
        don=("don", "sum"), doanh_thu=("doanh_thu", "sum"),
        so_ngay=("don", "size"))


# 4. KỲ SO SÁNH: CẢ THÁNG SO VỚI CẢ THÁNG, NỬA THÁNG SO VỚI NỬA THÁNG
def ky_truoc(tu, den, nam):
    lui = pd.DateOffset(years=1) if nam else pd.DateOffset(months=1)
    t, d = tu - lui, den - lui
    if den == den + CUOI_THANG:                  # hết tháng thì lấy hết tháng
        d = d + CUOI_THANG
    return t, d


def tong_ky(ngay, tu, den):
    x = ngay.loc[tu:den]
    return dict(tu=tu, den=den, ngay=len(x), don=int(x["don"].sum()),
                dt=int(x["doanh_thu"].sum()),
                cuoi_tuan=int((x.index.day_of_week >= 5).sum()))


def mo_ta(k):
    return f"{k['tu']:%d/%m}-{k['den']:%d/%m/%Y}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", default=qd.FILE)
    ap.add_argument("--den", help="chỉ lấy đơn đến hết ngày dd/mm/yyyy")
    a = ap.parse_args()
    df = doc_file(a.file)
    print(f"Đọc {a.file}: {so(len(df))} dòng")
    if a.den:                                    # như thể chạy vào ngày đó
        df = df[df["luc"] < pd.to_datetime(a.den, format="%d/%m/%Y")
                + pd.Timedelta(days=1)]
    df, n_trung = lam_sach(df)
    print(f"Bỏ {so(n_trung)} dòng trùng mã đơn, còn {so(len(df))} đơn")
    dem = df["trang_thai"].value_counts()
    print("Trạng thái: " + " | ".join(f"{t} {so(n)}" for t, n in dem.items()))

    ngay = theo_ngay(df)
    print(f"Dữ liệu từ {ngay.index[0]:%d/%m/%Y} đến {ngay.index[-1]:%d/%m/%Y}: "
          f"{len(ngay)} ngày, {int((ngay['don'] == 0).sum())} ngày không có đơn")

    den = ngay.index[-1]
    tu = den.replace(day=1)
    nay = tong_ky(ngay, tu, den)
    print(f"--- Kỳ báo cáo {mo_ta(nay)}: {nay['ngay']} ngày ---")
    print(f"Doanh thu {so(nay['dt'])} đồng, {so(nay['don'])} đơn")
    print(f"Trung bình {so(nay['dt'] / nay['ngay'])} đồng/ngày, "
          f"{so(nay['dt'] / nay['don'])} đồng/đơn")
    k = ngay.loc[tu:den, "doanh_thu"]
    for ten, i in (("cao nhất", k.idxmax()), ("thấp nhất", k.idxmin())):
        print(f"Ngày {ten}: {i:%d/%m} ({THU[i.day_of_week]}) {so(k[i])} đồng")

    so_sanh = [("Kỳ báo cáo", nay, None)]
    print("--- So với cùng kỳ ---")
    for ten, nam in (("Tháng trước", False), ("Cùng kỳ năm trước", True)):
        t, d = ky_truoc(tu, den, nam)
        if t < ngay.index[0]:
            print(f"{ten}: chưa có dữ liệu")
            continue
        truoc = tong_ky(ngay, t, d)
        so_sanh.append((ten, truoc, pt(nay["dt"], truoc["dt"])))
        print(f"{ten} {mo_ta(truoc)}: {so(truoc['dt'])} đồng ({pt(nay['dt'], truoc['dt'])})")
        if nam:
            print(f"Số ngày cuối tuần trong kỳ: {nay['cuoi_tuan']} so với "
                  f"{truoc['cuoi_tuan']}")

    tuan = gom(ngay, "W-MON")
    thang = gom(ngay, "MS")
    print("--- 4 tuần gần nhất (thứ Hai đến Chủ nhật) ---")
    for dau, r in tuan.tail(4).iterrows():
        ghi = "" if r["so_ngay"] == 7 else f"  (mới có {int(r['so_ngay'])} ngày)"
        print(f"{dau:%d/%m}-{dau + pd.Timedelta(days=6):%d/%m}"
              f"{so(r['doanh_thu']):>17} đồng{ghi}")
    thang = thang.assign(du=thang["so_ngay"] == thang.index.days_in_month)

    # 5. XUẤT EXCEL
    n = ngay.copy()
    n["tb7"] = n["doanh_thu"].rolling(7).mean().round(0)
    n["tuan_truoc"] = (n["doanh_thu"] / n["doanh_thu"].shift(7) - 1)
    n["tuan_truoc"] = n["tuan_truoc"].replace([float("inf")], float("nan"))
    sheet_ngay = pd.DataFrame({
        "Ngày": n.index.strftime("%d/%m/%Y"),
        "Thứ": [THU[i] for i in n.index.day_of_week], "Số đơn": n["don"],
        "Doanh thu": n["doanh_thu"], "TB 7 ngày": n["tb7"],
        "So với cùng thứ tuần trước": n["tuan_truoc"]}).iloc[::-1]
    sheet_tuan = pd.DataFrame({
        "Tuần bắt đầu": tuan.index.strftime("%d/%m/%Y"),
        "Số ngày có dữ liệu": tuan["so_ngay"], "Số đơn": tuan["don"],
        "Doanh thu": tuan["doanh_thu"],
        "So với tuần trước": (tuan["doanh_thu"].pct_change()
                              .where(tuan["so_ngay"] == 7))}).iloc[::-1]
    sheet_thang = pd.DataFrame({
        "Tháng": thang.index.strftime("%m/%Y"), "Số đơn": thang["don"],
        "Doanh thu": thang["doanh_thu"],
        "So với tháng trước": (thang["doanh_thu"].pct_change(1)
                               .where(thang["du"] & thang["du"].shift(1, fill_value=False))),
        "So với cùng tháng năm trước": (thang["doanh_thu"].pct_change(12)
                               .where(thang["du"] & thang["du"].shift(12, fill_value=False)))
    }).iloc[::-1]
    sheet_ky = pd.DataFrame({
        "Kỳ": [f"{t}: {mo_ta(k)}" for t, k, _ in so_sanh],
        "Số ngày": [k["ngay"] for _, k, _ in so_sanh],
        "Số đơn": [k["don"] for _, k, _ in so_sanh],
        "Doanh thu": [k["dt"] for _, k, _ in so_sanh],
        "TB mỗi ngày": [round(k["dt"] / k["ngay"]) for _, k, _ in so_sanh],
        "Ngày cuối tuần": [k["cuoi_tuan"] for _, k, _ in so_sanh]})
    sheet_ky["So với kỳ báo cáo"] = [None] + [
        sheet_ky["Doanh thu"][0] / v - 1 for v in sheet_ky["Doanh thu"][1:]]
    sheet_note = pd.DataFrame({"Mục": [
        "Dữ liệu", "Doanh thu", "Bỏ trùng", "Tuần", "Lưu ý"], "Nội dung": [
        f"{a.file}, đến {den:%d/%m/%Y}",
        f"tiền hàng của đơn {', '.join(qd.TINH_DOANH_THU)}; chưa gồm phí ship",
        "mã đơn xuất hiện nhiều lần thì giữ dòng cuối cùng",
        "thứ Hai đến Chủ nhật; tuần chưa đủ 7 ngày không tính % thay đổi",
        "Đơn Đang giao có thể bị huỷ hoặc hoàn sau này: số cũ có thể đổi."]})
    ten_file = f"doanh_thu_den_{den:%d_%m_%Y}.xlsx"
    ghi_excel(ten_file, {"Theo ngày": sheet_ngay, "Theo tuần": sheet_tuan,
                         "Theo tháng": sheet_thang, "Cùng kỳ": sheet_ky,
                         "Ghi chú": sheet_note})
    print(f"Đã ghi {ten_file}, 5 sheet:")
    print("  Theo ngày, Theo tuần, Theo tháng, Cùng kỳ, Ghi chú")


if __name__ == "__main__":
    main()
