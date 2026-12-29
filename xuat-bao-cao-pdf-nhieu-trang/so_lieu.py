"""Đọc file Excel vận đơn, kiểm tra dữ liệu và tính mọi con số của báo cáo."""
import sys
from difflib import get_close_matches

import pandas as pd

from cau_hinh import COT, FILE_EXCEL, NGUONG_DUNG_HAN, SHEET


def so(n):
    return f"{n:,.0f}".replace(",", ".")


def pt(x):
    return f"{x:.1f}".replace(".", ",") + "%"


def doc_du_lieu(duong_dan=FILE_EXCEL):
    df = pd.read_excel(duong_dan, sheet_name=SHEET)
    for cot in COT:
        if cot not in df.columns:
            gan = get_close_matches(cot, map(str, df.columns), n=1)
            sys.exit(f"LỖI: file {duong_dan}\n  thiếu cột: {cot}\n"
                     f"  cột gần giống trong file: {', '.join(gan) or 'không có'}"
                     "\nSửa tiêu đề trong file Excel, hoặc sửa mục COT "
                     "trong cau_hinh.py.\nChưa tạo file PDF nào.")
    df = df[list(COT)].rename(columns=COT)
    for c in ("ngay_tao", "han", "ngay_giao"):
        df[c] = pd.to_datetime(df[c], errors="coerce")
    trung = df[df.duplicated("ma")]
    df = df.drop_duplicates("ma")
    sai_ngay = df[df["ngay_giao"] < df["ngay_tao"]]
    df = df.drop(sai_ngay.index)
    return df, trung, sai_ngay


def tinh_so_lieu(df):
    giao = df[df["trang_thai"] == "Đã giao"].copy()
    giao["tre"] = (giao["ngay_giao"] - giao["han"]).dt.days.clip(lower=0)
    hoan = df[df["trang_thai"] == "Hoàn hàng"]
    co_ket_qua = len(giao) + len(hoan)        # đơn đang giao chưa tính tỷ lệ
    kpi = {"tong": len(df), "giao": len(giao), "hoan": len(hoan),
           "dang_giao": int((df["trang_thai"] == "Đang giao").sum()),
           "thanh_cong": len(giao) / co_ket_qua * 100,
           "dung_han": (giao["tre"] == 0).mean() * 100,
           "cuoc": int(df["cuoc"].sum())}
    theo_tinh = df.groupby("tinh").agg(
        don=("ma", "size"),
        hoan=("trang_thai", lambda s: (s == "Hoàn hàng").sum()))
    theo_tinh["dung_han"] = giao.groupby("tinh")["tre"].apply(
        lambda s: (s == 0).mean() * 100)
    theo_tinh = theo_tinh.sort_values("don", ascending=False)
    theo_ngay = df.groupby(df["ngay_tao"].dt.day).size().rename("don")
    dh_ngay = giao.groupby(giao["ngay_tao"].dt.day)["tre"].apply(
        lambda s: (s == 0).mean() * 100)
    theo_ngay = pd.concat([theo_ngay, dh_ngay.rename("dung_han")], axis=1)
    tre = giao[giao["tre"] > 0].sort_values(["tre", "ma"],
                                            ascending=[False, True])
    return kpi, theo_tinh, theo_ngay, tre, hoan


if __name__ == "__main__":
    df, trung, sai_ngay = doc_du_lieu(*sys.argv[1:2])
    kpi, theo_tinh, theo_ngay, tre, hoan = tinh_so_lieu(df)
    print(f"Loại {len(trung)} dòng trùng mã vận đơn: "
          + ", ".join(trung["ma"]))
    print(f"Tách {len(sai_ngay)} dòng ngày giao trước ngày tạo: "
          + ", ".join(sai_ngay["ma"]))
    print(f"Vận đơn hợp lệ: {so(kpi['tong'])}")
    print(f"  Đã giao {so(kpi['giao'])} · Hoàn {kpi['hoan']} · "
          f"Đang giao {kpi['dang_giao']}")
    print(f"Tỷ lệ giao thành công: {pt(kpi['thanh_cong'])}"
          " (chưa tính đơn đang giao)")
    print(f"Tỷ lệ giao đúng hạn:   {pt(kpi['dung_han'])}"
          f" · {len(tre)} đơn trễ hạn")
    print(f"Tổng cước:             {so(kpi['cuoc'])} đồng")
    thap = theo_ngay["dung_han"].idxmin()
    print(f"Ngày nhiều đơn nhất: {theo_ngay['don'].idxmax()}/11 "
          f"({theo_ngay['don'].max()} đơn)")
    print(f"Ngày đúng hạn thấp nhất: {thap}/11 "
          f"({pt(theo_ngay.loc[thap, 'dung_han'])})")
    cam = theo_ngay.index[theo_ngay["dung_han"] < NGUONG_DUNG_HAN]
    print(f"Ngày đúng hạn dưới {NGUONG_DUNG_HAN}% (tô cam): "
          + ", ".join(f"{d}/11" for d in cam))
