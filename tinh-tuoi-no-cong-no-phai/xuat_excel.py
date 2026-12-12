"""Ghi kết quả tuổi nợ ra file Excel nhiều sheet, có định dạng sẵn."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

XANH = PatternFill("solid", fgColor="1F6F54")
DO = PatternFill("solid", fgColor="F8CBAD")
COT_NGAY = {"Ngày hóa đơn", "Hạn thanh toán"}
COT_TIEN = {"Số tiền", "Đã thu", "Còn nợ", "Số tiền (đồng)", "Tổng còn nợ",
            "0–30 ngày", "31–60 ngày", "61–90 ngày", "Trên 90 ngày",
            "Chưa đến hạn"}


def ghi_excel(duong_dan, g, kh, chi_tiet, can_kt, ghi_chu):
    tong_hop = g.rename_axis("nhom").reset_index().rename(columns={
        "nhom": "Nhóm tuổi nợ", "so_hd": "Số hóa đơn",
        "so_tien": "Số tiền (đồng)", "ty_le": "Tỷ lệ (%)"})
    tong_hop["Tỷ lệ (%)"] = tong_hop["Tỷ lệ (%)"].round(1)
    theo_khach = kh.rename_axis(index="khach", columns=None).reset_index()
    theo_khach = theo_khach.rename(columns={"khach": "Khách hàng"})
    ct = chi_tiet.sort_values(["tuoi", "so_hd"], ascending=[False, True])
    ct = ct[["so_hd", "khach", "ngay_hd", "han", "so_tien", "da_thu",
             "con_no", "tuoi", "nhom"]]
    ct.columns = ["Số hóa đơn", "Khách hàng", "Ngày hóa đơn", "Hạn thanh toán",
                  "Số tiền", "Đã thu", "Còn nợ", "Tuổi nợ (ngày)", "Nhóm"]
    kt = can_kt[["so_hd", "khach", "ngay_hd", "han", "so_tien", "da_thu",
                 "van_de"]].copy()
    kt.columns = ["Số hóa đơn", "Khách hàng", "Ngày hóa đơn", "Hạn thanh toán",
                  "Số tiền", "Đã thu", "Vấn đề"]
    kt["Xác nhận của kế toán"] = ""
    gc = pd.DataFrame({"Mục": list(ghi_chu), "Giá trị": list(ghi_chu.values())})
    gc["Giá trị"] = gc["Giá trị"].astype(str)

    cac_sheet = {"Tổng hợp": tong_hop, "Theo khách hàng": theo_khach,
                 "Chi tiết hóa đơn": ct, "Cần kiểm tra": kt, "Ghi chú": gc}
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as w:
        for ten, bang in cac_sheet.items():
            bang.to_excel(w, sheet_name=ten, index=False)
            ws = w.sheets[ten]
            for i, cot in enumerate(bang.columns, 1):
                chu = get_column_letter(i)
                ws[f"{chu}1"].fill = XANH
                ws[f"{chu}1"].font = Font(bold=True, color="FFFFFF")
                rong = max([len(str(cot))] + [len(str(v)) for v in bang[cot]])
                ws.column_dimensions[chu].width = min(rong + 3, 46)
                fmt = ("dd/mm/yyyy" if cot in COT_NGAY
                       else "#,##0" if cot in COT_TIEN else None)
                if fmt:
                    for o in ws[chu][1:]:
                        o.number_format = fmt
            ws.freeze_panes = "B2"
            ws.auto_filter.ref = ws.dimensions
        # Tô đỏ ô quá 90 ngày còn nợ ở sheet Theo khách hàng
        ws = w.sheets["Theo khách hàng"]
        vi_tri = list(theo_khach.columns).index("Trên 90 ngày") + 1
        for o in ws[get_column_letter(vi_tri)][1:]:
            if o.value and o.value > 0:
                o.fill = DO
