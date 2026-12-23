"""Ghi kết quả phân nhóm RFM ra file Excel đã định dạng sẵn."""
import pandas as pd
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font, PatternFill

import quy_tac as Q

FILE = "phan_nhom_khach_hang.xlsx"
XANH = PatternFill("solid", fgColor="1F6F54")
MAU_NHOM = {"VIP": "C6EFCE", "Sắp rời bỏ": "F8CBAD", "Khách mới": "DDEBF7"}


def dinh_dang(ws, cot_tien=()):
    ws.freeze_panes = "C2"                         # giữ tiêu đề + 2 cột đầu
    ws.auto_filter.ref = ws.dimensions             # nút lọc
    for o in ws[1]:
        o.font, o.fill = Font(bold=True, color="FFFFFF"), XANH
    for cot in ws.columns:
        rong = max(len(str(o.value or "")) for o in cot)
        ws.column_dimensions[cot[0].column_letter].width = min(rong + 2, 45)
        if cot[0].value in cot_tien:
            for o in cot[1:]:
                o.number_format = "#,##0"


def ghi_excel(rfm, th, thieu_sdt):
    kh = rfm.reset_index().sort_values(["nhom", "tong_tien"],
                                       ascending=[True, False])
    kh = kh[["khach", "ten", "nhom", "lan_cuoi", "so_ngay", "so_don",
             "tong_tien", "diem_r", "diem_f", "diem_m", "goi_y"]]
    kh.columns = ["Số điện thoại", "Tên khách", "Nhóm", "Lần mua cuối",
                  "Số ngày chưa mua", "Số đơn", "Tổng tiền", "Điểm R",
                  "Điểm F", "Điểm M", "Gợi ý chăm sóc"]
    kh["Lần mua cuối"] = kh["Lần mua cuối"].dt.strftime("%d/%m/%Y")
    tq = th.reset_index()[["nhom", "so_khach", "pt_khach", "doanh_thu",
                           "pt_doanh_thu", "ngay_tb", "don_tb"]]
    tq.columns = ["Nhóm", "Số khách", "% khách", "Doanh thu", "% doanh thu",
                  "Số ngày chưa mua TB", "Số đơn TB"]
    tq["Gợi ý chăm sóc"] = [g for _, _, g in Q.NHOM]
    srb = kh[kh["Nhóm"] == "Sắp rời bỏ"]          # danh sách cần gọi trước
    ct = thieu_sdt[["ma_don", "ngay", "sdt", "ten", "tien"]].copy()
    ct["ngay"] = ct["ngay"].dt.strftime("%d/%m/%Y")
    ct.columns = ["Mã đơn", "Ngày đặt", "Số điện thoại", "Tên khách",
                  "Tổng tiền"]
    ghi_chu = pd.DataFrame({"Quy tắc": [
        f"Ngày chốt: {Q.NGAY_CHOT:%d/%m/%Y}",
        f"Chỉ tính đơn: {', '.join(Q.TRANG_THAI_TINH)}",
        "Điểm R theo số ngày chưa mua: ≤30=5, ≤60=4, ≤120=3, ≤240=2, hơn=1",
        "Điểm F theo số đơn: 1=1, 2=2, 3-4=3, 5-7=4, từ 8=5",
        f"Điểm M: chia {Q.SO_PHAN_M} phần bằng nhau theo tổng tiền",
        "Nhóm xét từ trên xuống, lấy nhóm đầu tiên khớp (xem quy_tac.py)",
        "Dữ liệu giả lập, quy tắc chỉ là ví dụ"]})

    with pd.ExcelWriter(FILE, engine="openpyxl") as w:
        tq.to_excel(w, sheet_name="Tổng quan nhóm", index=False)
        kh.to_excel(w, sheet_name="Khách hàng", index=False)
        srb.to_excel(w, sheet_name="Sắp rời bỏ", index=False)
        ct.to_excel(w, sheet_name="Thiếu số điện thoại", index=False)
        ghi_chu.to_excel(w, sheet_name="Ghi chú", index=False)
        for ten, ws in w.sheets.items():
            dinh_dang(ws, ("Doanh thu", "Tổng tiền"))
        ws = w.sheets["Khách hàng"]
        vung = f"A2:K{ws.max_row}"
        for nhom, mau in MAU_NHOM.items():         # tô cả dòng theo nhóm
            ws.conditional_formatting.add(vung, FormulaRule(
                formula=[f'$C2="{nhom}"'], fill=PatternFill("solid",
                                                             bgColor=mau)))
    return FILE
