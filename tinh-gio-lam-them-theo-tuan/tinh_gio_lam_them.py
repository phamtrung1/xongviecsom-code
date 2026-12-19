"""Tính giờ làm thêm theo ngày, tuần, tháng, năm; cảnh báo vượt mức cấu hình."""
import argparse
import sys

import pandas as pd

import cau_hinh as ch
from xuat_excel import ghi_excel

GIO = lambda phut: round(phut / 60, 2)


def muc(gio, tran):                       # so một con số với mức trần
    if gio > tran:
        return "Vượt mức"
    if gio >= tran * ch.TY_LE_SAP_CHAM:
        return "Sắp chạm"
    return ""


def doc_file(duong_dan):
    bang = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
    thieu = [c for c in ch.COT.values() if c not in bang.columns]
    if thieu:
        sys.exit(f"LỖI: file thiếu cột {thieu}")
    bang = bang.rename(columns={v: k for k, v in ch.COT.items()})
    bang["ngay"] = pd.to_datetime(bang["ngay"], format=ch.DINH_DANG_NGAY,
                                  errors="coerce")
    for cot in ("tu", "den"):             # chỉ nhận đúng dạng HH:MM
        bang[cot] = bang[cot].fillna("").str.strip()
        so = bang[cot].str.extract(r"^(\d{1,2}):(\d{2})$").astype(float)
        bang[cot + "_p"] = (so[0] * 60 + so[1]).where(
            (so[0] < 24) & (so[1] < 60))
    sai = bang[bang[["ngay", "tu_p", "den_p"]].isna().any(axis=1)
               | (bang["tu_p"] == bang["den_p"])]
    if len(sai):
        print(f"LỖI: {len(sai)} dòng có ngày hoặc giờ sai dạng "
              f"(cần dd/mm/yyyy và HH:MM):")
        for i, r in sai.head(6).iterrows():   # i + 2: số dòng khi mở file
            print(f"  dòng {i + 2}: {r['ma_nv']}  từ={r['tu'] or '(trống)':<8}"
                  f" đến={r['den'] or '(trống)'}")
        sys.exit("Sửa các dòng trên trong file gốc rồi chạy lại.")
    return bang


def lam_sach(bang):
    truoc = len(bang)
    bang = bang.drop_duplicates(["ma_nv", "ngay", "tu", "den"]).copy()
    qua_dem = bang["den_p"] < bang["tu_p"]        # 20:00 đến 01:30
    bang["phut"] = bang["den_p"] - bang["tu_p"] + qua_dem * 1440
    bang["ghi_chu"] = qua_dem.map({True: "qua nửa đêm", False: ""})
    le = pd.to_datetime(ch.NGAY_LE, format=ch.DINH_DANG_NGAY)
    nghi = ~bang["ngay"].dt.day_of_week.isin(ch.NGAY_LAM_VIEC)
    bang["loai"] = "thường"
    bang.loc[nghi, "loai"] = "nghỉ"
    bang.loc[bang["ngay"].isin(le), "loai"] = "lễ"
    bang["thu_hai"] = bang["ngay"] - pd.to_timedelta(
        bang["ngay"].dt.day_of_week, unit="D")      # tuần tính từ thứ Hai
    return bang, truoc - len(bang), int(qua_dem.sum())


def nhan_tuan(thu_hai):
    cn = thu_hai + pd.Timedelta(days=6)
    return f"{thu_hai:%d/%m}-{cn:%d/%m}"


def tinh(bang, luy_ke, tran_tuan, tran_thang, tran_nam):
    canh_bao = []
    trong_thang = (bang["ngay"].dt.month == ch.THANG) & (
        bang["ngay"].dt.year == ch.NAM)
    # 1) Theo ngày: so với trần ngày thường / ngày nghỉ
    ngay = bang[trong_thang].groupby(["ma_nv", "ho_ten", "ngay", "loai"],
                                     as_index=False)["phut"].sum()
    for _, r in ngay.iterrows():
        tran = ch.TRAN_NGAY_THUONG if r["loai"] == "thường" else ch.TRAN_NGAY_NGHI
        if GIO(r["phut"]) > tran:
            canh_bao.append([r["ma_nv"], r["ho_ten"], "Ngày",
                             f"{r['ngay']:%d/%m}", GIO(r["phut"]), tran,
                             "Vượt mức"])
    # 2) Theo tuần: mọi tuần có ít nhất 1 ngày thuộc tháng cần tính
    tuan = bang.groupby(["ma_nv", "ho_ten", "thu_hai"],
                        as_index=False)["phut"].sum()
    cuoi_du_lieu = bang["ngay"].max()
    thang_cua_tuan = tuan["thu_hai"] + pd.Timedelta(days=6)
    tuan = tuan[(thang_cua_tuan.dt.month == ch.THANG) |
                (tuan["thu_hai"].dt.month == ch.THANG)]
    for _, r in tuan.iterrows():
        if m := muc(GIO(r["phut"]), tran_tuan):
            chua_het = r["thu_hai"] + pd.Timedelta(days=6) > cuoi_du_lieu
            canh_bao.append([r["ma_nv"], r["ho_ten"], "Tuần",
                             nhan_tuan(r["thu_hai"]) + (" (chưa hết)"
                             if chua_het else ""), GIO(r["phut"]),
                             tran_tuan, m])
    # 3) Theo tháng và lũy kế năm
    t = bang[trong_thang].pivot_table(index=["ma_nv", "ho_ten", "phong"],
                                      columns="loai", values="phut",
                                      aggfunc="sum", fill_value=0)
    t = t.reindex(columns=["thường", "nghỉ", "lễ"], fill_value=0)
    thang = pd.DataFrame({"Giờ ngày thường": GIO(t["thường"]),
                          "Giờ ngày nghỉ": GIO(t["nghỉ"]),
                          "Giờ ngày lễ": GIO(t["lễ"])}).reset_index()
    thang = luy_ke.merge(thang, on="ma_nv", how="left")   # đủ mọi nhân viên
    thang = thang.fillna({"ho_ten": "(không có phiếu)", "phong": "",
                          "Giờ ngày thường": 0, "Giờ ngày nghỉ": 0,
                          "Giờ ngày lễ": 0})
    thang["Giờ tháng"] = thang[["Giờ ngày thường", "Giờ ngày nghỉ",
                                "Giờ ngày lễ"]].sum(axis=1).round(2)
    thang["Giờ năm"] = (thang["T1-T10"] + thang["Giờ tháng"]).round(2)
    thang["Còn lại năm"] = (tran_nam - thang["Giờ năm"]).clip(lower=0)
    thang = thang[["ma_nv", "ho_ten", "phong", "Giờ ngày thường",
                   "Giờ ngày nghỉ", "Giờ ngày lễ", "Giờ tháng", "T1-T10",
                   "Giờ năm", "Còn lại năm"]]
    for _, r in thang.iterrows():
        for pham_vi, cot, tran in [("Tháng", "Giờ tháng", tran_thang),
                                   ("Năm", "Giờ năm", tran_nam)]:
            if m := muc(r[cot], tran):
                nhan = f"{ch.THANG:02d}/{ch.NAM}" if pham_vi == "Tháng" \
                    else f"{ch.NAM} (lũy kế)"
                canh_bao.append([r["ma_nv"], r["ho_ten"], pham_vi, nhan,
                                 r[cot], tran, m])
    canh_bao = pd.DataFrame(canh_bao, columns=["Mã NV", "Họ tên", "Phạm vi",
                            "Thời gian", "Số giờ", "Mức trần", "Mức"])
    canh_bao = canh_bao.sort_values(["Mức", "Mã NV"], ascending=[False, True])
    return thang, tuan, canh_bao


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?",
                    default="du_lieu/lam_them_26-10_30-11.csv")
    ap.add_argument("--tuan", type=float, default=ch.TRAN_TUAN)
    ap.add_argument("--thang", type=float, default=ch.TRAN_THANG)
    ap.add_argument("--nam", type=float, default=ch.TRAN_NAM)
    a = ap.parse_args()
    print(f"Cấu hình: trần ngày {ch.TRAN_NGAY_THUONG} giờ, tuần {a.tuan:g}, "
          f"tháng {a.thang:g}, năm {a.nam:g}; sắp chạm từ "
          f"{ch.TY_LE_SAP_CHAM:.0%}")
    bang = doc_file(a.file)
    print(f"Đọc {len(bang)} dòng, {bang['ma_nv'].nunique()} nhân viên, "
          f"từ {bang['ngay'].min():%d/%m} đến {bang['ngay'].max():%d/%m}")
    bang, so_trung, so_qua_dem = lam_sach(bang)
    print(f"Bỏ {so_trung} dòng nhập trùng; {so_qua_dem} ca qua nửa đêm "
          f"tính trọn vào ngày bắt đầu")
    luy_ke = pd.read_csv(ch.FILE_LUY_KE, encoding="utf-8-sig").rename(
        columns={"Mã NV": "ma_nv", "Giờ làm thêm T1-T10": "T1-T10"})
    thang, tuan, canh_bao = tinh(bang, luy_ke, a.tuan, a.thang, a.nam)

    n_ngoai = int((bang["ngay"].dt.month != ch.THANG).sum())
    print(f"{n_ngoai} dòng của tháng trước chỉ dùng để cộng tuần "
          f"{nhan_tuan(bang['thu_hai'].min())}")
    print(f"Tháng {ch.THANG:02d}/{ch.NAM}: {thang['Giờ tháng'].sum():g} giờ "
          f"làm thêm ({thang['Giờ ngày thường'].sum():g} ngày thường, "
          f"{thang['Giờ ngày nghỉ'].sum():g} ngày nghỉ)")
    khong = (thang["ho_ten"] == "(không có phiếu)").sum()
    print(f"Tổng hợp {len(thang)} nhân viên ({khong} người không có phiếu "
          f"tháng {ch.THANG}, vẫn xét lũy kế)")
    print(f"Cao nhất: {thang['Giờ tháng'].max():g} giờ/tháng, "
          f"{tuan['phut'].max() / 60:g} giờ/tuần")
    print("Cảnh báo:")
    for pv in ["Ngày", "Tuần", "Tháng", "Năm"]:
        x = canh_bao[canh_bao["Phạm vi"] == pv]
        print(f"  {pv:<6} vượt mức {(x['Mức'] == 'Vượt mức').sum():>3}"
              f"   sắp chạm {(x['Mức'] == 'Sắp chạm').sum():>3}")
    print(f"Tổng: {len(canh_bao)} dòng cảnh báo, "
          f"{canh_bao['Mã NV'].nunique()} người")

    tuan_rong = tuan.assign(tuan=tuan["thu_hai"].map(nhan_tuan)).pivot_table(
        index=["ma_nv", "ho_ten"], columns="tuan", values="phut",
        aggfunc="sum", fill_value=0).div(60).round(2)
    tuan_rong = tuan_rong[sorted(tuan_rong.columns,
                                 key=lambda s: (s[3:5], s[:2]))].reset_index()
    ten = {"ma_nv": "Mã NV", "ho_ten": "Họ tên", "phong": "Phòng ban",
           "T1-T10": "Lũy kế T1-T10"}
    chi_tiet = bang.assign(ngay=bang["ngay"].dt.strftime("%d/%m/%Y"),
                           gio=GIO(bang["phut"]))[
        ["ma_nv", "ho_ten", "ngay", "loai", "tu", "den", "gio", "ghi_chu"]]
    chi_tiet.columns = ["Mã NV", "Họ tên", "Ngày", "Loại ngày", "Từ giờ",
                        "Đến giờ", "Số giờ", "Ghi chú"]
    cau_hinh = pd.DataFrame(
        [["Trần ngày thường (giờ)", ch.TRAN_NGAY_THUONG],
         ["Trần ngày nghỉ, lễ (giờ)", ch.TRAN_NGAY_NGHI],
         ["Trần tuần (giờ)", a.tuan], ["Trần tháng (giờ)", a.thang],
         ["Trần năm (giờ)", a.nam], ["Sắp chạm từ", ch.TY_LE_SAP_CHAM],
         ["Tuần tính từ", "thứ Hai đến Chủ nhật"]], columns=["Mục", "Giá trị"])
    ra = f"lam_them_T{ch.THANG}_{ch.NAM}.xlsx"
    ghi_excel(ra, {"Tổng hợp tháng": thang.rename(columns=ten),
                   "Theo tuần": tuan_rong.rename(columns=ten),
                   "Cảnh báo": canh_bao, "Chi tiết phiếu": chi_tiet,
                   "Cấu hình": cau_hinh}, a.tuan, a.thang, a.nam)
    print(f"Đã ghi {ra}: 5 sheet")


if __name__ == "__main__":
    main()
