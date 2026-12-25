"""Ghi báo cáo lợi nhuận ra Excel: mỗi bảng một sheet, định dạng sẵn."""
import pandas as pd
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from phi_mau import BAO_BI, PHI_HOAN_THEO_SHIP, PHI_KENH

COT_TUNG_DON = ["Mã đơn hàng", "Ngày đặt", "Kênh bán", "Trạng thái",
                "Tiền hàng", "Giảm giá của shop", "Doanh thu", "Phí sàn",
                "Phí thanh toán", "Phí ship khách trả", "Phí ship thực tế",
                "Ship shop chịu", "Giá vốn", "Bao bì", "Lợi nhuận"]


def gia_dinh_phi():
    dong = [[k, f"{float(v['hoa_hong']):.1%}", f"{float(v['thanh_toan']):.1%}",
             v["co_dinh"]] for k, v in PHI_KENH.items()]
    bang = pd.DataFrame(dong, columns=["Kênh bán", "Hoa hồng", "Phí thanh toán",
                                       "Phí cố định/đơn"])
    ghi_chu = pd.DataFrame({"Kênh bán": [
        f"Bao bì mỗi đơn: {BAO_BI} đồng",
        f"Đơn hoàn: ship 2 chiều, phí hoàn = {float(PHI_HOAN_THEO_SHIP):.0%} ship đi",
        "Mức phí là VÍ DỤ của shop giả định, không phải biểu phí của sàn nào"]})
    return pd.concat([bang, ghi_chu], ignore_index=True)


def dinh_dang(ws, cot_tien):
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    for o in ws[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor="1F6F54")
    for i, cot in enumerate(ws.iter_cols(min_row=1, max_row=ws.max_row), 1):
        rong = max(len(str(o.value or "")) for o in cot)
        ws.column_dimensions[get_column_letter(i)].width = min(rong + 2, 46)
        if cot[0].value in cot_tien:
            for o in cot[1:]:
                o.number_format = "#,##0"
            if cot[0].value == "Lợi nhuận":
                vung = f"{cot[1].coordinate}:{cot[-1].coordinate}"
                ws.conditional_formatting.add(vung, CellIsRule(
                    operator="lessThan", formula=["0"],
                    font=Font(color="C00000", bold=True),
                    fill=PatternFill("solid", fgColor="FBE3E3")))


def ghi_excel(file, kenh, kq, sp, lo):
    tung_don = kq.reset_index()[COT_TUNG_DON]
    tung_don["Ngày đặt"] = tung_don["Ngày đặt"].dt.strftime("%d/%m/%Y")
    don_lo = lo.reset_index()[COT_TUNG_DON + ["Nguyên nhân"]]
    don_lo["Ngày đặt"] = don_lo["Ngày đặt"].dt.strftime("%d/%m/%Y")
    bang = {"Theo kênh": kenh, "Từng đơn": tung_don, "Theo sản phẩm": sp,
            "Đơn lỗ": don_lo.sort_values("Lợi nhuận"), "Giả định phí": gia_dinh_phi()}
    cot_tien = set(COT_TUNG_DON[4:]) | {"Lợi nhuận/SP"}
    with pd.ExcelWriter(file, engine="openpyxl") as w:
        for ten, df in bang.items():
            df.to_excel(w, sheet_name=ten, index=False)
            dinh_dang(w.sheets[ten], cot_tien)
