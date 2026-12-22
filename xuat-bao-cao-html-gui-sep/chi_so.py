"""Đọc file Excel bán hàng và tính các chỉ số cho báo cáo."""
import pandas as pd

COT_BAT_BUOC = ["Ngày", "Mã đơn", "Khách hàng", "Nhân viên",
                "Nhóm hàng", "Doanh thu", "Đã thu"]


class LoiDuLieu(Exception):
    """Dữ liệu sai mẫu: dừng lại thay vì tạo báo cáo sai."""


def so_vn(n):
    """1234567 -> '1.234.567'."""
    return f"{int(n):,}".replace(",", ".")


def trieu(n):
    """152345000 -> '152,3' (triệu đồng, dấu phẩy kiểu Việt Nam)."""
    return f"{n / 1e6:.1f}".replace(".", ",")


def phan_tram(x):
    """0.1234 -> '12,3%'."""
    return f"{x * 100:.1f}%".replace(".", ",")


def doc_excel(duong_dan):
    """Đọc 2 sheet, kiểm tra cột và tên nhân viên; sai mẫu thì dừng."""
    file = pd.read_excel(duong_dan, sheet_name=None)
    for ten in ("Đơn hàng", "Mục tiêu"):
        if ten not in file:
            raise LoiDuLieu(f"Thiếu sheet '{ten}'")
    don, muc_tieu = file["Đơn hàng"], file["Mục tiêu"]
    thieu = [c for c in COT_BAT_BUOC if c not in don.columns]
    if thieu:
        raise LoiDuLieu("Thiếu cột: " + ", ".join(thieu))
    don["Ngày"] = pd.to_datetime(don["Ngày"])
    la = sorted(set(don["Nhân viên"]) - set(muc_tieu["Nhân viên"]))
    if la:
        raise LoiDuLieu("Nhân viên chưa có trong sheet Mục tiêu: "
                        + ", ".join(la))
    return don, muc_tieu


def tinh(don, muc_tieu, ky):
    """Tính chỉ số của tháng `ky` (ví dụ '2026-11'), so với tháng trước."""
    thang = don["Ngày"].dt.to_period("M")
    nay = don[thang == pd.Period(ky)]
    truoc = don[thang == pd.Period(ky) - 1]
    tong = int(nay["Doanh thu"].sum())
    tong_truoc = int(truoc["Doanh thu"].sum())
    da_thu = int(nay["Đã thu"].sum())

    theo_nv = nay.groupby("Nhân viên")["Doanh thu"].sum()
    nhan_vien = []
    for _, r in muc_tieu.iterrows():
        dt = int(theo_nv.get(r["Nhân viên"], 0))
        mt = int(r["Mục tiêu"])
        nhan_vien.append({"ten": r["Nhân viên"], "doanh_thu": dt,
                          "muc_tieu": mt, "ty_le": dt / mt, "dat": dt >= mt})
    nhan_vien.sort(key=lambda x: -x["doanh_thu"])

    theo_nhom = (nay.groupby("Nhóm hàng")["Doanh thu"].sum()
                 .sort_values(ascending=False))
    no = nay.assign(no=nay["Doanh thu"] - nay["Đã thu"])
    no = (no.groupby("Khách hàng")["no"].sum().sort_values(ascending=False))
    khach_no = [{"ten": k, "no": int(v)} for k, v in no.head(3).items()
                if v > 0]
    return {
        "ky": pd.Period(ky), "den_ngay": nay["Ngày"].max(),
        "tong": tong, "tong_truoc": tong_truoc,
        "doi": tong / tong_truoc - 1,
        "so_don": len(nay), "so_don_truoc": len(truoc),
        "da_thu": da_thu, "cong_no": tong - da_thu,
        "nhan_vien": nhan_vien,
        "so_dat": sum(1 for x in nhan_vien if x["dat"]),
        "nhom_hang": [{"ten": k, "doanh_thu": int(v)}
                      for k, v in theo_nhom.items()],
        "khach_no": khach_no,
    }
