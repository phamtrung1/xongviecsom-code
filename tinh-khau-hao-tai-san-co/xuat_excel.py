"""Ghi kết quả ra file Excel 4 sheet và định dạng bằng openpyxl."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


def ghi_excel(kq, nhom, can_kt, qd, ten_file):
    ghi_chu = pd.DataFrame({"Quy định đã dùng": [
        f"Năm tính: {qd.NAM}",
        "Phương pháp: đường thẳng, nguyên giá chia đều theo tháng",
        "Tháng đưa vào sử dụng: trích từ ngày bắt đầu dùng, theo số ngày",
        "Tháng thanh lý: thôi trích từ ngày thanh lý, theo số ngày",
        "Làm tròn: tính lũy kế rồi làm tròn đến đồng, mức tháng = chênh lệch",
        "Giá trị thanh lý ước tính: 0 đồng",
        f"Dưới {qd.NGUONG_TSCD:,} đồng: chưa tính, xem sheet Cần kiểm tra",
        "Dữ liệu giả lập, quy định chỉ là ví dụ",
    ]})
    with pd.ExcelWriter(ten_file, engine="openpyxl") as xw:
        kq.to_excel(xw, sheet_name="Khấu hao", index=False)
        nhom.to_excel(xw, sheet_name="Theo nhóm", index=False)
        can_kt.to_excel(xw, sheet_name="Cần kiểm tra", index=False)
        ghi_chu.to_excel(xw, sheet_name="Ghi chú", index=False)
        for ws in xw.book.worksheets:
            ws.freeze_panes = "C2" if ws.title == "Khấu hao" else "A2"
            ws.auto_filter.ref = ws.dimensions
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = PatternFill("solid", fgColor="1F6F54")
            for cot in ws.columns:
                dai = max(len(str(o.value or "")) for o in cot)
                ws.column_dimensions[get_column_letter(cot[0].column)].width = min(dai + 3, 46)
            for hang in ws.iter_rows(min_row=2):
                for o in hang:
                    if isinstance(o.value, (int, float)):
                        o.number_format = "#,##0"
        ws = xw.book["Khấu hao"]
        hong = PatternFill("solid", fgColor="F8CBAD")
        for hang in ws.iter_rows(min_row=2):
            if hang[-1].value == "Thanh lý trong năm":
                for o in hang:
                    o.fill = hong
