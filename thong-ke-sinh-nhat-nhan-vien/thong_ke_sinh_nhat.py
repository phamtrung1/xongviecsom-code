"""Thống kê sinh nhật nhân viên theo tháng từ danh sách nhân sự (Excel).

Cách chạy:  python thong_ke_sinh_nhat.py [file_nhan_su.xlsx]
"""
import calendar
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill

from cau_hinh import (CHUC_SOM_KHI_NGHI, COT_CAN_CO, DINH_DANG_CHU,
                      FILE_NHAN_SU, NAM, NAM_SINH_HOP_LE, NGAY_LE,
                      NGAY_THAY_29_02, TRANG_THAI_NGHI)

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy",
       "Chủ nhật"]
GOC_EXCEL = date(1899, 12, 30)               # số sê-ri 1 = 31/12/1899


def tim_tieu_de(duong_dan):
    """Tìm dòng tiêu đề trong 10 dòng đầu (file chi nhánh hay có dòng tên)."""
    tho = pd.read_excel(duong_dan, header=None, dtype=object)
    for i in range(min(10, len(tho))):
        hang = [str(x).strip() for x in tho.iloc[i]]
        if all(c in hang for c in COT_CAN_CO):
            bang = tho.iloc[i + 1:].dropna(how="all").copy()
            bang.columns = hang
            bang["Dòng Excel"] = bang.index + 1
            return bang, i + 1
    thay = [str(x) for x in tho.iloc[0] if pd.notna(x)]
    sys.exit(f"LỖI: 10 dòng đầu không có dòng tiêu đề đủ các cột:\n"
             f"  {', '.join(COT_CAN_CO)}\n  Dòng 1 đang là: {', '.join(thay)}\n"
             "  Sửa: đổi tên cột trong file, hoặc sửa COT_CAN_CO "
             "trong cau_hinh.py")


def chuan_hoa_ngay(v):
    """Trả về (ngày sinh, kiểu ô) nếu đọc được, hoặc (None, lý do lỗi)."""
    if v is None or (isinstance(v, float) and pd.isna(v)) or not str(v).strip():
        return None, "Trống ngày sinh"
    if isinstance(v, datetime):
        d, kieu = v.date(), "ô ngày tháng"
    elif isinstance(v, (int, float)):
        d, kieu = GOC_EXCEL + timedelta(days=int(v)), "số sê-ri Excel"
    else:
        s = str(v).strip()
        for dang in DINH_DANG_CHU:
            try:
                d = datetime.strptime(s, dang).date()
                kieu = "chữ " + dang.replace("%d", "dd").replace(
                    "%m", "mm").replace("%Y", "yyyy")
                break
            except ValueError:
                pass
        else:
            return None, f"Không đọc được ngày '{s}'"
    if not NAM_SINH_HOP_LE[0] <= d.year <= NAM_SINH_HOP_LE[1]:
        return None, f"Năm sinh bất thường: {d:%d/%m/%Y} (ô gốc: {v})"
    return d, kieu


def sinh_nhat_trong_nam(d):
    if (d.month, d.day) == (2, 29) and not calendar.isleap(NAM):
        return date(NAM, *NGAY_THAY_29_02)
    return d.replace(year=NAM)


LE = {datetime.strptime(d, "%d/%m/%Y").date() for d in NGAY_LE}


def ngay_chuc(sn):
    """Lùi về ngày làm việc gần nhất nếu sinh nhật rơi vào ngày nghỉ."""
    d = sn
    while CHUC_SOM_KHI_NGHI and (d.weekday() >= 5 or d in LE):
        d -= timedelta(days=1)
    return d


def lap_danh_sach(bang):
    bang["Mã NV"] = bang["Mã NV"].astype(str).str.strip()
    bang["Họ tên"] = bang["Họ tên"].astype(str).str.split().str.join(" ")
    trung = bang.duplicated("Mã NV")
    nghi = bang["Trạng thái"].astype(str).str.strip() == TRANG_THAI_NGHI
    bang = bang[~trung & ~nghi]
    tot, loi = [], []
    for _, r in bang.iterrows():
        d, kieu = chuan_hoa_ngay(r["Ngày sinh"])
        if d is None:
            loi.append({"Dòng Excel": r["Dòng Excel"], "Mã NV": r["Mã NV"],
                        "Họ tên": r["Họ tên"], "Lý do": kieu})
            continue
        sn = sinh_nhat_trong_nam(d)
        tot.append({"Tháng": sn.month, "Sinh nhật": f"{sn:%d/%m}",
                    "Thứ": THU[sn.weekday()],
                    "Ngày chúc": f"{ngay_chuc(sn):%d/%m/%Y}",
                    "Mã NV": r["Mã NV"], "Họ tên": r["Họ tên"],
                    "Phòng ban": r["Phòng ban"],
                    "Ngày sinh": f"{d:%d/%m/%Y}", "Tuổi mới": NAM - d.year,
                    "Kiểu ô gốc": kieu, "_ngay": sn})
    ds = pd.DataFrame(tot).sort_values(["_ngay", "Mã NV"])
    return ds, pd.DataFrame(loi), int(trung.sum()), int(nghi.sum())


def ghi_excel(ra, ds, theo_thang, loi):
    with pd.ExcelWriter(ra, engine="openpyxl") as w:
        theo_thang.to_excel(w, sheet_name="Theo tháng", index=False)
        ds.drop(columns="_ngay").to_excel(w, sheet_name="Danh sách",
                                          index=False)
        loi.to_excel(w, sheet_name="Cần kiểm tra", index=False)
        for m in range(1, 13):
            thang = ds[ds["Tháng"] == m].drop(columns=["_ngay", "Kiểu ô gốc"])
            thang.to_excel(w, sheet_name=f"T{m:02d}", index=False)
        for ws in w.book.worksheets:
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for c in ws[1]:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = PatternFill("solid", fgColor="2E6B8F")
            for cot in ws.columns:
                rong = max(len(str(c.value or "")) for c in cot)
                ws.column_dimensions[cot[0].column_letter].width = rong + 3


if __name__ == "__main__":
    vao = sys.argv[1] if len(sys.argv) > 1 else FILE_NHAN_SU
    ra = (f"sinh_nhat_{NAM}.xlsx" if vao == FILE_NHAN_SU
          else f"{Path(vao).stem}_sinh_nhat_{NAM}.xlsx")
    bang, dong_td = tim_tieu_de(vao)
    print(f"Đọc {vao}: tiêu đề ở dòng {dong_td}, {len(bang)} dòng dữ liệu")
    ds, loi, n_trung, n_nghi = lap_danh_sach(bang)
    print(f"  Bỏ {n_trung} dòng trùng mã NV, bỏ {n_nghi} người đã nghỉ việc")
    print(f"  Đọc được ngày sinh: {len(ds)} người · cần kiểm tra: {len(loi)}")
    print("Cột Ngày sinh được đọc theo các kiểu:")
    for kieu, so in ds["Kiểu ô gốc"].value_counts().items():
        print(f"  {kieu:<18}{so:>4}")
    theo_thang = pd.crosstab(ds["Tháng"], ds["Phòng ban"], margins=True,
                             margins_name="Tổng").reset_index()
    theo_thang["Tháng"] = theo_thang["Tháng"].map(
        lambda m: m if m == "Tổng" else f"T{m:02d}")
    print(f"Sinh nhật năm {NAM} theo tháng ({len(ds)} người):")
    dem = ds["Tháng"].value_counts().reindex(range(1, 13), fill_value=0)
    o = [f"T{m:02d}: {so:>2}" for m, so in dem.items()]
    for i in range(0, 12, 6):
        print("  " + "   ".join(o[i:i + 6]))
    som = ds["Ngày chúc"].str[:5] != ds["Sinh nhật"]
    nam_truoc = ds["Ngày chúc"].str[-4:] != str(NAM)
    print(f"Sinh nhật rơi vào ngày nghỉ, lùi ngày chúc: {som.sum()} người")
    if nam_truoc.any():
        print(f"  trong đó {nam_truoc.sum()} người được chúc từ năm {NAM - 1}"
              ": " + ", ".join(ds.loc[nam_truoc, "Ngày chúc"].unique()))
    n29 = (ds["Ngày sinh"].str[:5] == "29/02").sum()
    print(f"Sinh ngày 29/02: {n29} người, năm {NAM} chúc vào ngày "
          f"{NGAY_THAY_29_02[1]:02d}/{NGAY_THAY_29_02[0]:02d}")
    ghi_excel(ra, ds, theo_thang, loi)
    print(f"Đã ghi {ra}")
    print("  15 sheet: Theo tháng, Danh sách, Cần kiểm tra, T01 đến T12")
