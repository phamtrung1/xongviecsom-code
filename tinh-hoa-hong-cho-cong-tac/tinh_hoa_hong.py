"""Tính hoa hồng bậc thang cho cộng tác viên từ file đơn hàng (.csv),
ghi file Excel 4 sheet.

Chạy:  python tinh_hoa_hong.py  [đường dẫn file đơn hàng]
"""
import sys

import pandas as pd

import quy_dinh as qd
from xuat_excel import ghi_excel


def so(x):                       # in số kiểu Việt Nam: 1234567 -> 1.234.567
    return f"{int(x):,}".replace(",", ".")


# 1. ĐỌC FILE VÀ KIỂM TRA
def doc_don(duong_dan):
    df = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig",
                     keep_default_na=False)
    thieu = [c for c in qd.COT if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: file thiếu cột {thieu}. Sửa mục COT trong quy_dinh.py")
    df = df.rename(columns=qd.COT)[list(qd.COT.values())]
    df["ngay"] = pd.to_datetime(df["ngay"], format=qd.DINH_DANG_NGAY,
                                errors="coerce")
    for cot in ["tien_hang", "giam_gia", "phi_ship"]:
        gia_tri = pd.to_numeric(df[cot], errors="coerce")
        sai = df.loc[gia_tri.isna(), cot]
        if len(sai):
            sys.exit(f"LỖI: cột '{cot}' có {so(len(sai))}/{so(len(df))} giá "
                     f"trị không phải số, ví dụ '{sai.iloc[0]}'.\n"
                     "Script cần số nguyên không dấu chấm, ví dụ 1250000.\n"
                     "Hãy xuất lại file hoặc đổi định dạng cột số trước.")
        df[cot] = gia_tri.astype("int64")
    if df["ngay"].isna().any():
        sys.exit("LỖI: có dòng ngày đặt sai định dạng dd/mm/yyyy hh:mm")
    return df


# 2. LÀM SẠCH: BỎ DÒNG LẶP, TÁCH ĐƠN KHÔNG TÍNH
def lam_sach(df, ds_ctv):
    lap = df.duplicated("ma_don", keep="first")
    if lap.sum() != df.duplicated(keep="first").sum():   # trùng mã, khác nội dung
        sys.exit("LỖI: có mã đơn trùng nhưng nội dung khác nhau, cần xem tay")
    df = df[~lap].copy()
    thang = pd.Period(pd.to_datetime(qd.THANG, format="%m/%Y"), "M")
    trong_thang = df["ngay"].dt.to_period("M") == thang
    co_ctv = df["ma_ctv"] != ""
    ma_hop_le = df["ma_ctv"].isin(ds_ctv["Mã CTV"])
    kiem = df[trong_thang & co_ctv & ~ma_hop_le]          # mã lạ: người xem
    tinh = df[trong_thang & ma_hop_le].copy()
    thong_ke = {
        "lap": int(lap.sum()),
        "ngoai_thang": int((~trong_thang).sum()),
        "khong_ctv": int((trong_thang & ~co_ctv).sum()),
        "ma_la": len(kiem),
    }
    return tinh, kiem, thong_ke


# 3. DOANH SỐ TỪNG NGƯỜI
def doanh_so(tinh, ds_ctv):
    tinh = tinh.copy()
    tinh["ds"] = tinh["tien_hang"] - tinh["giam_gia"]
    duoc = tinh[tinh["trang_thai"].isin(qd.TRANG_THAI_TINH)]
    bang = ds_ctv.rename(columns={"Mã CTV": "ma_ctv", "Họ tên": "ho_ten"})
    bang = bang[["ma_ctv", "ho_ten"]].set_index("ma_ctv")
    bang["so_don"] = duoc.groupby("ma_ctv").size()
    bang["doanh_so"] = duoc.groupby("ma_ctv")["ds"].sum()
    bang = bang.fillna({"so_don": 0, "doanh_so": 0})
    bang[["so_don", "doanh_so"]] = bang[["so_don", "doanh_so"]].astype("int64")
    return bang, tinh


# 4. HOA HỒNG BẬC THANG LŨY TIẾN TỪNG PHẦN
def tinh_bac(bang):
    tong_nghin = pd.Series(0, index=bang.index, dtype="int64")  # đồng x 100
    cot_bac = {}
    for i, (tu, den, ty_le) in enumerate(qd.BAC_THANG, 1):
        tran = bang["doanh_so"] if den is None else bang["doanh_so"].clip(upper=den)
        phan = (tran - tu).clip(lower=0)                  # phần rơi vào bậc i
        cot_bac[f"phan_bac{i}"] = phan
        tong_nghin += phan * ty_le
    bang = bang.assign(**cot_bac)
    bang["hoa_hong"] = tong_nghin // 100                  # làm tròn xuống đồng
    bang["bac_dat"] = sum((bang["doanh_so"] > tu).astype(int)
                          for tu, _, _ in qd.BAC_THANG)
    return bang


def main(duong_dan):
    ds_ctv = pd.read_csv(qd.FILE_CTV, dtype=str, encoding="utf-8-sig")
    df = doc_don(duong_dan)
    print(f"Đọc {so(len(df))} dòng đơn hàng, {len(ds_ctv)} cộng tác viên")
    print(f"Tháng tính: {qd.THANG}, doanh số = tiền hàng - giảm giá")
    print("Bậc thang (từng phần):")
    for tu, den, t in qd.BAC_THANG:
        dich = "trở lên" if den is None else f"đến {so(den)}"
        print(f"  từ {so(tu):>11} {dich:<18}{t}%")
    tinh, kiem, tk = lam_sach(df, ds_ctv)
    print(f"Bỏ {tk['lap']} dòng lặp, {tk['ngoai_thang']} đơn ngoài tháng, "
          f"{tk['khong_ctv']} đơn không CTV")
    print(f"Đưa {tk['ma_la']} đơn mã CTV lạ sang danh sách cần kiểm tra")
    bang, tinh = doanh_so(tinh, ds_ctv)
    loai = tinh[~tinh["trang_thai"].isin(qd.TRANG_THAI_TINH)]
    print(f"Còn {so(len(tinh))} đơn của CTV; loại {so(len(loai))} đơn "
          f"hủy/hoàn trả")
    print(f"Đơn được tính: {so(bang['so_don'].sum())}, "
          f"doanh số {so(bang['doanh_so'].sum())} đồng")
    bang = tinh_bac(bang)
    tong = int(bang["hoa_hong"].sum())
    ty_le = f"{tong / bang['doanh_so'].sum() * 100:.2f}".replace(".", ",")
    print(f"Tổng hoa hồng: {so(tong)} đồng ({ty_le}% doanh số)")
    for b in range(5):
        n = int((bang["bac_dat"] == b).sum())
        if n:
            ten = "chưa có doanh số" if b == 0 else f"đạt bậc {b}"
            print(f"  {n:>2} người {ten}")
    top = bang.nlargest(1, "hoa_hong").iloc[0]
    print(f"Cao nhất: {top['ho_ten']}, {so(top['doanh_so'])} đồng "
          f"-> {so(top['hoa_hong'])} đồng")
    ghi_excel(bang, kiem, qd, "hoa_hong_T11_2026.xlsx")
    print("Đã ghi hoa_hong_T11_2026.xlsx (4 sheet)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else qd.FILE_DON)
