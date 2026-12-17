"""Báo cáo KPI nhân viên kinh doanh: chỉ tiêu, thực hiện, % hoàn thành,
điểm KPI, xếp loại, xếp hạng. Chạy: python bao_cao_kpi.py [file_chi_tieu]"""
import sys

import pandas as pd

import quy_tac as Q
from xuat_excel import ghi_excel

CHI_TIEU = "du_lieu/chi_tieu_T11_2026.xlsx"
DON_HANG = "du_lieu/don_hang_T11_2026.csv"


def vn(x, le=0):                       # 1234567.8 -> "1.234.568" (kiểu Việt)
    s = f"{x:,.{le}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def pt(x):                             # 0.874 -> "87,4%"
    return "-" if pd.isna(x) else vn(x * 100, 1) + "%"


def chuan_ma(cot):                     # " nv007", "NV 007" -> "NV007"
    return cot.astype(str).str.upper().str.replace(r"\s+", "", regex=True)


def doc_chi_tieu(duong_dan):
    ct = pd.read_excel(duong_dan, dtype={"Mã NV": str})
    thieu = set(Q.COT_CHI_TIEU) - set(ct.columns)
    if thieu:
        sys.exit(f"DỪNG: file chỉ tiêu thiếu cột {', '.join(sorted(thieu))}")
    ct["Mã NV"] = chuan_ma(ct["Mã NV"])
    trung = ct[ct["Mã NV"].duplicated(keep=False)]
    if len(trung):
        print(f"DỪNG: file chỉ tiêu có {len(trung)} dòng trùng mã nhân viên:")
        for _, r in trung.iterrows():
            print(f"  {r['Mã NV']}  {r['Họ tên']:<22}"
                  f"chỉ tiêu {vn(r['Chỉ tiêu doanh số'])} đồng")
        sys.exit("Mỗi mã NV chỉ được một dòng. Xóa dòng thừa rồi chạy lại.")
    for c in ["Chỉ tiêu doanh số", "Chỉ tiêu KH mới"]:
        ct[c] = ct[c].where(ct[c] > 0)          # 0 hoặc trống = chưa giao
    return ct


def doc_don_hang(duong_dan):
    dh = pd.read_csv(duong_dan, dtype=str)
    thieu = set(Q.COT_DON_HANG) - set(dh.columns)
    if thieu:
        sys.exit(f"DỪNG: file đơn hàng thiếu cột {', '.join(sorted(thieu))}")
    dh["Mã NV"] = chuan_ma(dh["Mã NV"])
    so = dh["Doanh thu"].str.replace(".", "", regex=False).str.strip()
    if not so.str.fullmatch(r"\d+").all():
        sys.exit("DỪNG: cột Doanh thu có ô không phải số")
    dh["Doanh thu"] = so.astype("int64")
    dh["Ngày"] = pd.to_datetime(dh["Ngày"], format=Q.DINH_DANG_NGAY,
                                errors="coerce")
    if dh["Ngày"].isna().any():
        sys.exit("DỪNG: cột Ngày có ô sai định dạng ngày/tháng/năm")
    return dh


def loc_don(dh):
    trong_thang = dh["Ngày"].dt.strftime("%m/%Y") == Q.THANG
    duoc_tinh = dh["Trạng thái"].isin(Q.TRANG_THAI_TINH)
    return dh[trong_thang & duoc_tinh], (~trong_thang).sum(), \
        (trong_thang & ~duoc_tinh).sum()


def tong_hop(don, ct):
    ds = don.groupby("Mã NV")["Doanh thu"].sum().rename("Thực hiện DS")
    moi = don[don["Khách mới"] == "Có"]
    kh = moi.groupby("Mã NV")["Mã KH"].nunique().rename("KH mới")
    b = ct.merge(ds, on="Mã NV", how="left").merge(kh, on="Mã NV", how="left")
    b[["Thực hiện DS", "KH mới"]] = b[["Thực hiện DS", "KH mới"]].fillna(0)
    la = don[~don["Mã NV"].isin(ct["Mã NV"])]    # mã không có trong chỉ tiêu
    return b.rename(columns={"Chỉ tiêu doanh số": "Chỉ tiêu DS"}), la


def tinh_kpi(b):
    b["% DS"] = b["Thực hiện DS"] / b["Chỉ tiêu DS"]
    b["% KH mới"] = b["KH mới"] / b["Chỉ tiêu KH mới"]
    b["Điểm KPI"] = (Q.TRONG_SO_DS * b["% DS"].clip(upper=Q.TRAN)
                     + Q.TRONG_SO_KH * b["% KH mới"].clip(upper=Q.TRAN)
                     ).round(3)
    nguong = sorted(Q.XEP_LOAI.items(), key=lambda kv: kv[1])
    b["Xếp loại"] = pd.cut(b["Điểm KPI"], right=False,
                           bins=[v for _, v in nguong] + [float("inf")],
                           labels=[k for k, _ in nguong]).astype(object)
    b["Xếp loại"] = b["Xếp loại"].fillna("Chưa giao CT")
    b["Hạng"] = b["Điểm KPI"].rank(method="min", ascending=False)
    b["Hạng CN"] = b.groupby("Chi nhánh")["Điểm KPI"].rank(
        method="min", ascending=False)
    b[["Hạng", "Hạng CN"]] = b[["Hạng", "Hạng CN"]].astype("Int64")
    return b.sort_values(["Hạng", "Mã NV"], na_position="last")


def theo_chi_nhanh(b):
    co = b[b["Chỉ tiêu DS"].notna()]
    g = co.groupby("Chi nhánh", sort=False).agg(
        **{"Số NV": ("Mã NV", "size"), "Chỉ tiêu DS": ("Chỉ tiêu DS", "sum"),
           "Thực hiện DS": ("Thực hiện DS", "sum"),
           "Điểm KPI TB": ("Điểm KPI", "mean"),
           "Số NV loại A": ("Xếp loại", lambda s: (s == "A").sum())})
    g.insert(3, "% DS", g["Thực hiện DS"] / g["Chỉ tiêu DS"])
    g = g.sort_values("% DS", ascending=False)
    return g.round({"Điểm KPI TB": 3}).reset_index()


def can_kiem_tra(b, la):
    dong = [[r["Số đơn"], r["Mã NV"], "Mã NV không có trong chỉ tiêu",
             f"{vn(r['Doanh thu'])} đồng chưa tính"]
            for _, r in la.iterrows()]
    for _, r in b.iterrows():
        if pd.isna(r["Chỉ tiêu DS"]):
            dong.append(["", r["Mã NV"], "Chưa có chỉ tiêu, không xếp hạng",
                         f"đã bán {vn(r['Thực hiện DS'])} đồng"])
        elif r["Thực hiện DS"] == 0:
            dong.append(["", r["Mã NV"], "Không có đơn hoàn thành nào",
                         "xem nghỉ phép, file xuất"])
        for c in ["% DS", "% KH mới"]:
            if r[c] > Q.TRAN:
                dong.append(["", r["Mã NV"], f"{c} vượt trần",
                             f"đạt {pt(r[c])}, chỉ tính {pt(Q.TRAN)}"])
    return pd.DataFrame(dong, columns=["Số đơn", "Mã NV", "Vấn đề",
                                       "Chi tiết"])


def lam_bao_cao(file_chi_tieu=CHI_TIEU):
    ct = doc_chi_tieu(file_chi_tieu)
    dh = doc_don_hang(DON_HANG)
    don, ngoai_thang, khong_tinh = loc_don(dh)
    b, la = tong_hop(don, ct)
    return ct, dh, don, ngoai_thang, khong_tinh, tinh_kpi(b), la


COT = ["Hạng", "Mã NV", "Họ tên", "Chi nhánh", "Chỉ tiêu DS", "Thực hiện DS",
       "% DS", "Chỉ tiêu KH mới", "KH mới", "% KH mới", "Điểm KPI",
       "Xếp loại", "Hạng CN"]

if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else CHI_TIEU
    ct, dh, don, ngoai_thang, khong_tinh, b, la = lam_bao_cao(f)
    print(f"Đọc {len(ct)} dòng chỉ tiêu, {vn(len(dh))} dòng đơn hàng")
    print(f"  bỏ {ngoai_thang} đơn ngoài tháng {Q.THANG}, "
          f"{khong_tinh} đơn hủy/trả hàng")
    print(f"  tính {vn(len(don))} đơn hoàn thành, "
          f"{len(la)} đơn có mã NV lạ")
    tong = don["Doanh thu"].sum()
    print("Đối soát doanh thu đơn hoàn thành:")
    print(f"  tổng trong file      {vn(tong):>15} đồng")
    print(f"  cộng trong bảng KPI  {vn(b['Thực hiện DS'].sum()):>15} đồng")
    print(f"  mã NV lạ (chờ xử lý) {vn(la['Doanh thu'].sum()):>15} đồng")
    lech = tong - b["Thực hiện DS"].sum() - la["Doanh thu"].sum()
    print(f"  chênh lệch           {vn(lech):>15} đồng")
    cn = theo_chi_nhanh(b)
    ck = can_kiem_tra(b, la)
    xl = b["Xếp loại"].value_counts()
    print(f"Xếp hạng {b['Hạng'].notna().sum()}/{len(b)} nhân viên: "
          + ", ".join(f"{k} {xl.get(k, 0)}" for k in Q.XEP_LOAI))
    for _, r in b.head(3).iterrows():
        print(f"  hạng {r['Hạng']}  {r['Họ tên']:<20}{r['Chi nhánh']:<9}"
              f"DS {pt(r['% DS']):>6}  KPI {pt(r['Điểm KPI']):>6}")
    print("  ...")
    for _, r in b[b["Hạng"].notna()].tail(2).iterrows():
        print(f"  hạng {r['Hạng']} {r['Họ tên']:<20}{r['Chi nhánh']:<9}"
              f"DS {pt(r['% DS']):>6}  KPI {pt(r['Điểm KPI']):>6}")
    print(f"Danh sách cần kiểm tra: {len(ck)} dòng")
    for vd, n in ck["Vấn đề"].value_counts(sort=False).items():
        print(f"  {n:>2}  {vd}")
    ghi_chu = pd.DataFrame([
        ["Tháng", Q.THANG], ["Trạng thái được tính", ", ".join(Q.TRANG_THAI_TINH)],
        ["Trọng số doanh số", pt(Q.TRONG_SO_DS)],
        ["Trọng số khách mới", pt(Q.TRONG_SO_KH)],
        ["Trần mỗi chỉ tiêu", pt(Q.TRAN)],
        ["Xếp loại", ", ".join(f"{k} từ {pt(v)}" for k, v in Q.XEP_LOAI.items())],
        ["Đơn ngoài tháng đã bỏ", ngoai_thang],
        ["Đơn hủy/trả đã bỏ", khong_tinh]], columns=["Mục", "Giá trị"])
    ra = "bao_cao_KPI_T11_2026.xlsx"
    ghi_excel(ra, {"Bảng KPI": b[COT], "Theo chi nhánh": cn,
                   "Cần kiểm tra": ck, "Ghi chú": ghi_chu})
    print(f"Đã ghi {ra}: 4 sheet")
