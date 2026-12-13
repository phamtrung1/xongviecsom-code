"""Ghi kết quả ra file Excel 4 sheet và định dạng bằng openpyxl."""
import pandas as pd
from openpyxl.styles import Font, PatternFill

from cong_thuc import pt, so
from phi_san import BIEN_MAC_DINH, CHI_PHI_SHOP, LAM_TRON, SAN, THUE_KHAU_TRU

DAU = PatternFill("solid", fgColor="1F6F54")
DO = PatternFill("solid", fgColor="F4B6B6")      # đang lỗ sau phí
VANG = PatternFill("solid", fgColor="FFE699")    # có lãi nhưng dưới mục tiêu


def cau_hinh():
    """Lưu lại biểu phí đã dùng, để ai mở file cũng biết cách tính."""
    dong = []
    for san, p in SAN.items():
        for ten, tl in p["phi_phan_tram"].items():
            tran = p["tran_phi"].get(ten)
            dong.append([san, ten, f"{pt(tl)} giá bán" +
                         (f", tối đa {so(tran)} đ" if tran else "")])
        for ten, tien in p["phi_co_dinh"].items():
            dong.append([san, ten, f"{so(tien)} đ/đơn"])
    dong.append(["Cả hai sàn", "Thuế khấu trừ (ví dụ)", pt(THUE_KHAU_TRU)])
    dong += [["Shop", k, f"{so(v)} đ/đơn"] for k, v in CHI_PHI_SHOP.items()]
    dong += [["Shop", "Biên mặc định", f"{pt(BIEN_MAC_DINH, 0)} giá bán"],
             ["Shop", "Làm tròn lên", f"bội số {so(LAM_TRON)} đ"],
             ["Lưu ý", "Biểu phí MẪU, sàn giả định", "thay bằng phí thật"]]
    return pd.DataFrame(dong, columns=["Áp dụng", "Khoản", "Giá trị"])


def ghi_excel(ten_file, kq, boc, can_xem):
    bang = {"Giá đề xuất": kq, "Bóc tách Sàn A": boc, "Cần xem": can_xem,
            "Cấu hình": cau_hinh()}
    with pd.ExcelWriter(ten_file, engine="openpyxl") as w:
        for ten, df in bang.items():
            df.to_excel(w, sheet_name=ten, index=False)
            ws = w.sheets[ten]
            ws.freeze_panes = "C2"
            ws.auto_filter.ref = ws.dimensions
            for o in ws[1]:
                o.font, o.fill = Font(bold=True, color="FFFFFF"), DAU
            for i, cot in enumerate(df.columns, 1):
                chu = ws.cell(1, i).column_letter
                do_dai = [len(str(x)) for x in [cot, *df[cot]]]
                ws.column_dimensions[chu].width = min(40, max(do_dai) + 3)
                dang = "0.0%" if "Biên" in cot else "#,##0"
                for o in ws[chu][1:]:
                    o.number_format = dang
        ws = w.sheets["Giá đề xuất"]
        cot = list(kq.columns).index("Biên hiện tại") + 1
        for r, (b, muc) in enumerate(zip(kq["Biên hiện tại"],
                                         kq["Biên mong muốn"]), 2):
            if b < muc:
                ws.cell(r, cot).fill = DO if b < 0 else VANG
