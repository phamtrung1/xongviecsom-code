"""Đọc bảng công việc, xếp lịch, ghi file Excel có biểu đồ Gantt."""
import sys

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from lich import (MAU, NGAY_BAO_CAO, NGAY_GOC, LoiDuAn, doc_bang,
                  trang_thai, xep_lich)

FILE_VAO, FILE_RA = "cong_viec.xlsx", "tien_do_du_an.xlsx"
COT_NGAY_DAU = 7          # cột G: ngày đầu tiên của biểu đồ
DONG_VIEC_DAU = 3         # dòng 1: tháng, dòng 2: ngày, dòng 3 trở đi: việc

# ---------- Bước 1: đọc, kiểm tra, xếp lịch
try:
    bang = doc_bang(FILE_VAO)
    lich = xep_lich(bang)
except LoiDuAn as loi:
    print("DỪNG LẠI: bảng công việc có lỗi, chưa ghi file Gantt.")
    for dong in str(loi).split("\n"):
        print("  *", dong)
    print("Sửa trong cong_viec.xlsx rồi chạy lại.")
    sys.exit(1)

hom_nay = pd.Timestamp(NGAY_BAO_CAO)
lich["trang_thai"] = lich.apply(trang_thai, axis=1)
bd_du_an, kt_du_an = lich["bd"].min(), lich["kt"].max()
so_ngay_lam = len(pd.bdate_range(bd_du_an, kt_du_an))
print(f"Đọc {len(lich)} việc, {lich['nguoi'].nunique()} người phụ trách")
print(f"Dự án: {bd_du_an:%d/%m/%Y} đến {kt_du_an:%d/%m/%Y}, "
      f"{so_ngay_lam} ngày làm việc")
gang = lich[lich["gang"]]
print(f"Đường găng: {len(gang)} việc, {gang['so_ngay'].sum()} ngày")
print("  " + " → ".join(gang["ma"]))

# ---------- Bước 2: báo cáo tình hình tại ngày báo cáo
print(f"Tình hình ngày {hom_nay:%d/%m/%Y}:")
dem = lich["trang_thai"].value_counts()
for ten in ["Xong", "Đang làm", "Trễ hạn", "Quá ngày bắt đầu", "Chưa đến"]:
    print(f"  {ten:<18}{dem.get(ten, 0)} việc")
tre = lich[lich["trang_thai"] == "Trễ hạn"]
for _, r in tre.iterrows():
    print(f"Trễ hạn: {r['ma']} {r['viec']} ({r['nguoi']}), "
          f"hạn {r['kt']:%d/%m}, mới {r['xong']:.0f}%")
    if r["gang"]:
        print("  Nằm trên đường găng: trễ thì ngày kết thúc dự án lùi theo")
    else:
        print(f"  Không nằm trên đường găng, còn dự trữ {r['du_tru']} ngày")
cho = lich[lich["trang_thai"] == "Quá ngày bắt đầu"]
for _, r in cho.iterrows():
    chua_xong = [t for t in r["truoc"]
                 if lich.set_index("ma").loc[t, "xong"] < 100]
    print(f"Chưa bắt đầu: {r['ma']} (dự kiến {r['bd']:%d/%m}), "
          f"đang chờ {', '.join(chua_xong) or 'không việc nào'}")

# ---------- Bước 3: ghi Excel (sheet Lịch + sheet Gantt)
ngay_ve = pd.date_range(bd_du_an, kt_du_an, freq="D")      # cả thứ Bảy, CN
bang_lich = pd.DataFrame({
    "Mã": lich["ma"], "Công việc": lich["viec"],
    "Người phụ trách": lich["nguoi"], "Số ngày": lich["so_ngay"],
    "Bắt đầu": lich["bd"], "Kết thúc": lich["kt"],
    "% xong": lich["xong"], "Dự trữ (ngày)": lich["du_tru"],
    "Đường găng": lich["gang"].map({True: "x", False: ""}),
    "Trạng thái": lich["trang_thai"]})
td = lambda ma: PatternFill("solid", fgColor=MAU[ma])      # noqa: E731

with pd.ExcelWriter(FILE_RA, engine="openpyxl") as ghi:
    bang_lich.to_excel(ghi, sheet_name="Lịch", index=False)
    ws = ghi.book["Lịch"]
    for cot, rong in zip("ABCDEFGHIJ", [6, 34, 16, 9, 12, 12, 9, 13, 11, 18]):
        ws.column_dimensions[cot].width = rong
    for o in ws[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor="1E6B52")
    for hang in ws.iter_rows(min_row=2, min_col=5, max_col=6):
        for o in hang:
            o.number_format = "dd/mm/yyyy"
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    gt = ghi.book.create_sheet("Gantt")
    gt.cell(1, 1, "Biểu đồ Gantt: mở cửa hàng thứ hai (dữ liệu giả lập)")
    gt.cell(1, 1).font = Font(bold=True, size=12)
    for j, ten in enumerate(["Mã", "Công việc", "Người", "Bắt đầu",
                             "Kết thúc", "% xong"], 1):
        o = gt.cell(2, j, ten)
        o.font, o.fill = Font(bold=True, color="FFFFFF"), td("xong")
    for k, ngay in enumerate(ngay_ve):
        cot = COT_NGAY_DAU + k
        o = gt.cell(2, cot, ngay.to_pydatetime())
        o.number_format = "d"
        o.alignment = Alignment(horizontal="center")
        o.font = Font(size=8, bold=ngay == hom_nay)
        if ngay == hom_nay:
            o.fill = td("hom_nay")
        elif ngay.weekday() >= 5:
            o.fill = td("cuoi_tuan")
        if k == 0 or ngay.day == 1:                         # nhãn tháng
            gt.cell(1, cot, f"Th{ngay.month}").font = Font(size=8, bold=True)
        gt.column_dimensions[get_column_letter(cot)].width = 3.2
    for ten, rong in zip("ABCDEF", [6, 32, 9, 11, 11, 8]):
        gt.column_dimensions[ten].width = rong

    for i, r in enumerate(lich.itertuples(), DONG_VIEC_DAU):
        gt.cell(i, 1, r.ma)
        gt.cell(i, 2, r.viec).font = Font(bold=bool(r.gang))
        gt.cell(i, 3, r.nguoi)
        gt.cell(i, 4, r.bd.to_pydatetime()).number_format = "dd/mm"
        gt.cell(i, 5, r.kt.to_pydatetime()).number_format = "dd/mm"
        gt.cell(i, 6, r.xong / 100).number_format = "0%"
        ngay_viec = list(pd.bdate_range(r.bd, r.kt))
        so_xong = round(r.xong / 100 * len(ngay_viec))
        tre_han = r.kt < hom_nay and r.xong < 100
        for k, ngay in enumerate(ngay_ve):                  # nền cuối tuần
            if ngay.weekday() >= 5:
                gt.cell(i, COT_NGAY_DAU + k).fill = td("cuoi_tuan")
        for n, ngay in enumerate(ngay_viec):
            mau = ("xong" if n < so_xong
                   else "tre" if tre_han else "ke_hoach")
            cot = COT_NGAY_DAU + int((ngay - bd_du_an).days)
            gt.cell(i, cot).fill = td(mau)
    gt.freeze_panes = gt.cell(DONG_VIEC_DAU, COT_NGAY_DAU)
    cuoi = DONG_VIEC_DAU + len(lich) + 1
    for j, (ma, chu) in enumerate([
            ("xong", "Phần đã làm xong"), ("ke_hoach", "Kế hoạch, chưa làm"),
            ("tre", "Phần còn lại của việc trễ hạn"),
            ("hom_nay", f"Ngày báo cáo {hom_nay:%d/%m/%Y}")]):
        gt.cell(cuoi + j, 1).fill = td(ma)
        gt.cell(cuoi + j, 2, chu)
    gt.cell(cuoi + 4, 2, "Chữ đậm = việc nằm trên đường găng")

print(f"Đã ghi {FILE_RA}: 2 sheet (Lịch, Gantt), "
      f"biểu đồ rộng {len(ngay_ve)} ngày lịch")
