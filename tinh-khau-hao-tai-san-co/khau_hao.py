"""Tính khấu hao đường thẳng cho cả danh sách tài sản cố định.

Chạy:  python khau_hao.py  [đường dẫn file CSV]
"""
import calendar
import sys
from fractions import Fraction

import pandas as pd

import quy_dinh as qd
from xuat_excel import ghi_excel


def vn(so):
    return f"{int(so):,}".replace(",", ".")        # 1250000 -> 1.250.000


def doc_tien(o):
    s = str(o).strip().replace(".", "").replace(" ", "")
    return int(s) if s.isdigit() else None


# 1. ĐỌC FILE VÀ KIỂM TRA: CÓ LỖI LÀ DỪNG, CHƯA TÍNH GÌ
def doc_file(duong_dan):
    bang = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
    thieu = [c for c in qd.COT if c not in bang.columns]
    if thieu:
        sys.exit(f"Thiếu cột: {', '.join(thieu)}")
    bang = bang.rename(columns=qd.COT).fillna("")
    bang["ngay_goc"] = bang["ngay_sd"]
    bang["ngay_sd"] = pd.to_datetime(bang["ngay_sd"], format=qd.DINH_DANG_NGAY,
                                     errors="coerce")
    bang["ngay_tl"] = pd.to_datetime(bang["ngay_tl"].where(bang["ngay_tl"] != ""),
                                     format=qd.DINH_DANG_NGAY, errors="coerce")
    bang["gia_tri"] = bang["nguyen_gia"].map(doc_tien)
    bang["so_nam"] = pd.to_numeric(bang["so_nam"], errors="coerce")
    loi = []
    for i, r in bang.iterrows():
        if pd.isna(r.ngay_sd):
            loi.append((i + 2, r.ma, f"ngày sử dụng '{r.ngay_goc}' sai"))
        if pd.isna(r.gia_tri) or r.gia_tri <= 0:
            loi.append((i + 2, r.ma, f"nguyên giá '{r.nguyen_gia}' không đọc được"))
        if pd.isna(r.so_nam) or r.so_nam <= 0:
            loi.append((i + 2, r.ma, "thời gian khấu hao phải là số năm > 0"))
        if pd.notna(r.ngay_tl) and r.ngay_tl < r.ngay_sd:
            loi.append((i + 2, r.ma, "thanh lý trước ngày sử dụng"))
    for i, ma in bang.loc[bang["ma"].duplicated(), "ma"].items():
        loi.append((i + 2, ma, "mã tài sản trùng với một dòng phía trên"))
    if loi:
        print(f"DỪNG: {len(loi)} lỗi trong {duong_dan}, chưa tính gì.")
        for dong, ma, ly_do in loi[:5]:
            print(f"  dòng {dong}, {ma}: {ly_do}")
        sys.exit(1)
    bang["gia_tri"] = bang["gia_tri"].astype("int64")
    return bang


# 2. TÍNH THEO NGÀY: THÁNG ĐẦU VÀ THÁNG THANH LÝ CHỈ TÍNH SỐ NGÀY DÙNG
def phan_thang(r, nam, thang):
    """Phần của tháng (nam, thang) mà tài sản được trích khấu hao."""
    so_ngay = calendar.monthrange(nam, thang)[1]
    if (nam, thang) < (r.ngay_sd.year, r.ngay_sd.month):
        return Fraction(0)
    tu = r.ngay_sd.day if (nam, thang) == (r.ngay_sd.year, r.ngay_sd.month) else 1
    den = so_ngay
    if pd.notna(r.ngay_tl):
        if (nam, thang) > (r.ngay_tl.year, r.ngay_tl.month):
            return Fraction(0)
        if (nam, thang) == (r.ngay_tl.year, r.ngay_tl.month):
            den = r.ngay_tl.day - 1                # thôi trích từ ngày thanh lý
    return Fraction(max(0, den - tu + 1), so_ngay)


def thang_da_dung(r, nam, thang):
    """Số tháng (có phần lẻ) đã trích tính đến hết tháng (nam, thang)."""
    tong, y, m = Fraction(0), r.ngay_sd.year, r.ngay_sd.month
    while (y, m) <= (nam, thang):
        tong += phan_thang(r, y, m)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return min(tong, int(r.so_nam) * 12)           # hết thời gian thì dừng


def luy_ke(r, nam, thang):
    """Hao mòn lũy kế đến hết tháng, làm tròn đến đồng (nửa đồng lên)."""
    x = int(r.gia_tri) * thang_da_dung(r, nam, thang) / (int(r.so_nam) * 12)
    return int(x + Fraction(1, 2))


def muc_thang(r, nam, thang):                      # lũy kế tháng này - tháng trước
    truoc = luy_ke(r, nam - 1, 12) if thang == 1 else luy_ke(r, nam, thang - 1)
    return luy_ke(r, nam, thang) - truoc


def trang_thai(r, dau_nam, cuoi_nam):
    if pd.notna(r.ngay_tl):
        return "Thanh lý trong năm"
    if cuoi_nam >= r.gia_tri:
        return "Đã hết từ trước" if dau_nam >= r.gia_tri else "Hết khấu hao"
    return "Mới trong năm" if r.ngay_sd.year == qd.NAM else "Đang khấu hao"


# 3. CẢ DANH SÁCH: MỖI TÀI SẢN MỘT DÒNG, 12 CỘT THÁNG
def tinh(bang):
    dong = []
    for r in bang.itertuples():
        theo_thang = [muc_thang(r, qd.NAM, t) for t in range(1, 13)]
        dau, cuoi = luy_ke(r, qd.NAM - 1, 12), luy_ke(r, qd.NAM, 12)
        dong.append({
            "Mã TS": r.ma, "Tên tài sản": r.ten, "Nhóm": r.nhom,
            "Ngày sử dụng": r.ngay_sd.strftime("%d/%m/%Y"),
            "Nguyên giá": r.gia_tri, "Số năm": int(r.so_nam),
            **{f"T{i + 1}": v for i, v in enumerate(theo_thang)},
            f"Khấu hao {qd.NAM}": sum(theo_thang),
            "Hao mòn đầu năm": dau, "Hao mòn cuối năm": cuoi,
            "Giá trị còn lại": r.gia_tri - cuoi,
            "Trạng thái": trang_thai(r, dau, cuoi),
        })
    return pd.DataFrame(dong)


def tong_hop_nhom(kq):
    col = f"Khấu hao {qd.NAM}"
    con_so = kq[kq["Trạng thái"] != "Thanh lý trong năm"]
    t = kq.groupby("Nhóm")[col].sum().to_frame()
    t.insert(0, "Số tài sản", kq.groupby("Nhóm").size())
    t.insert(1, "Nguyên giá", con_so.groupby("Nhóm")["Nguyên giá"].sum())
    t["Giá trị còn lại"] = con_so.groupby("Nhóm")["Giá trị còn lại"].sum()
    t = t.fillna(0).astype(int).reset_index()
    return t[["Nhóm", "Số tài sản", "Nguyên giá", col, "Giá trị còn lại"]]


def tach_duoi_nguong(bang):
    duoi = bang["gia_tri"] < qd.NGUONG_TSCD
    kt = pd.DataFrame({"Mã TS": bang.loc[duoi, "ma"],
                       "Tên tài sản": bang.loc[duoi, "ten"],
                       "Nguyên giá": bang.loc[duoi, "gia_tri"],
                       "Vấn đề": f"Dưới {vn(qd.NGUONG_TSCD)} đồng: chưa tính",
                       "Kế toán xác nhận": ""})
    return bang[~duoi], kt


if __name__ == "__main__":
    FILE = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/ds_tai_san_2026.csv"
    bang = doc_file(FILE)
    bang, can_kt = tach_duoi_nguong(bang)
    kq = tinh(bang)
    nhom = tong_hop_nhom(kq)
    col = f"Khấu hao {qd.NAM}"
    print(f"Năm {qd.NAM}, đường thẳng, tháng đầu và tháng thanh lý tính theo ngày")
    print(f"Đọc {FILE.split('/')[-1]}: {len(bang) + len(can_kt)} dòng, 0 lỗi nhập")
    print(f"Tách ra cần kiểm tra (dưới {vn(qd.NGUONG_TSCD)} đồng): {len(can_kt)}")
    print(f"Tính khấu hao: {len(kq)} tài sản x 12 tháng = {len(kq) * 12} ô")
    print(f"Khấu hao năm {qd.NAM}: {vn(kq[col].sum())} đồng")
    thang = kq[[f"T{i}" for i in range(1, 13)]].sum()
    print(f"Tháng 1: {vn(thang['T1'])} · tháng 12: {vn(thang['T12'])} đồng")
    print("Theo trạng thái:")
    for ten, so in kq["Trạng thái"].value_counts().items():
        print(f"  {ten:<22}{so:>3} tài sản")
    ghi_excel(kq, nhom, can_kt, qd, f"khau_hao_{qd.NAM}.xlsx")
    print(f"Đã ghi: khau_hao_{qd.NAM}.xlsx (4 sheet)")
