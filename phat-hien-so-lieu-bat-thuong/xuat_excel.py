"""Ghi kết quả ra file Excel 5 sheet và định dạng bằng openpyxl."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

import quy_tac as Q

DO = PatternFill("solid", fgColor="F8CBAD")      # tăng bất thường
XANH = PatternFill("solid", fgColor="BDD7EE")    # giảm bất thường
TIEU_DE = PatternFill("solid", fgColor="1F6F54")


def dinh_dang(ws, cot_tien):
    for o in ws[1]:
        o.font, o.fill = Font(bold=True, color="FFFFFF"), TIEU_DE
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    for cot in ws.iter_cols(min_row=1):
        rong = max(len(str(o.value or "")) for o in cot[:60])
        ws.column_dimensions[cot[0].column_letter].width = min(rong + 2, 48)
        if cot[0].value in cot_tien or (cot_tien == "*" and cot[0].column > 2):
            for o in cot[1:]:
                o.number_format = "#,##0"


def ghi_excel(df, bang, bt, pl, ten_file):
    can_xem = pd.DataFrame({
        "Tháng": bt["thang"].dt.strftime("%m/%Y"),
        "Chi nhánh": bt["chi_nhanh"], "Khoản mục": bt["khoan_muc"],
        "Thực chi": bt["thuc_chi"], "Mức thường": bt["muc_thuong"].round(),
        "Chênh lệch": bt["chenh"].round(),
        "Tăng/giảm %": (bt["chenh"] / bt["muc_thuong"] * 100).round(0),
        "Điểm lệch": bt["diem"].round(1),
        "Cùng kỳ năm trước": bt["cung_ky"],
        "Gợi ý kiểm tra": bt["goi_y"], "Người kiểm tra ghi chú": ""})
    tong = bang.copy()
    tong.columns = [t.strftime("%m/%Y") for t in tong.columns]
    tong = tong.rename_axis(["Chi nhánh", "Khoản mục"]).reset_index()
    khoa = set(zip(bt["chi_nhanh"], bt["khoan_muc"], bt["thang"]))
    phieu = df[[(a, b, c) in khoa for a, b, c in
                zip(df["chi_nhanh"], df["khoan_muc"], df["thang"])]]
    phieu = phieu.assign(ngay=phieu["ngay"].dt.strftime("%d/%m/%Y"))
    phieu = phieu.drop(columns="thang").rename(
        columns={v: k for k, v in Q.COT.items()})
    phieu_lon = pd.DataFrame({
        "Ngày": pl["ngay"].dt.strftime("%d/%m/%Y"), "Số phiếu": pl["so_phieu"],
        "Chi nhánh": pl["chi_nhanh"], "Khoản mục": pl["khoan_muc"],
        "Diễn giải": pl["dien_giai"], "Số tiền": pl["so_tien"],
        "Phiếu thường (trung vị)": pl["phieu_thuong"].round(),
        "Gấp mấy lần": pl["gap"].round(1), "Người kiểm tra ghi chú": ""})
    quy_tac = pd.DataFrame({"Quy tắc": [
        f"So với trung vị {Q.SO_THANG_LICH_SU} tháng liền trước",
        f"Bất thường khi điểm lệch từ {str(Q.DIEM_NGUONG).replace('.', ',')}"
        " (tăng hoặc giảm)",
        f"và chênh lệch từ {Q.vnd(Q.NGUONG_TIEN)} đồng",
        f"Soi từng phiếu: từ {Q.vnd(Q.NGUONG_PHIEU)} đồng và gấp "
        f"{Q.GAP_GO_THUA_0} lần trung vị phiếu 6 tháng trước",
        "Gợi ý kiểm tra chỉ là chỗ bắt đầu xem, không phải kết luận",
        "Dữ liệu giả lập, quy tắc là ví dụ: chỉnh trong quy_tac.py"]})

    with pd.ExcelWriter(ten_file, engine="openpyxl") as w:
        can_xem.to_excel(w, sheet_name="Cần xem", index=False)
        tong.to_excel(w, sheet_name="Tổng theo tháng", index=False)
        phieu.to_excel(w, sheet_name="Phiếu liên quan", index=False)
        phieu_lon.to_excel(w, sheet_name="Phiếu lớn bất thường", index=False)
        quy_tac.to_excel(w, sheet_name="Quy tắc", index=False)
        dinh_dang(w.sheets["Cần xem"], {"Thực chi", "Mức thường",
                                        "Chênh lệch", "Cùng kỳ năm trước"})
        dinh_dang(w.sheets["Phiếu lớn bất thường"],
                  {"Số tiền", "Phiếu thường (trung vị)"})
        dinh_dang(w.sheets["Tổng theo tháng"], "*")
        dinh_dang(w.sheets["Phiếu liên quan"], {"Số tiền"})
        ws = w.sheets["Tổng theo tháng"]           # tô màu ô bất thường
        dong = {(a, b): i + 2 for i, (a, b) in
                enumerate(zip(tong["Chi nhánh"], tong["Khoản mục"]))}
        cot = {t: j + 3 for j, t in enumerate(bang.columns)}
        for r in bt.itertuples():
            o = ws.cell(dong[(r.chi_nhanh, r.khoan_muc)], cot[r.thang])
            o.fill = DO if r.chenh > 0 else XANH
        w.sheets["Quy tắc"].column_dimensions[get_column_letter(1)].width = 64
