"""Ghi kết quả ra file Excel 3 sheet và định dạng bằng openpyxl."""
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def ghi_excel(bang, kiem, qd, ten_file):
    chinh = bang.reset_index()[["ma_ctv", "ho_ten", "so_don", "doanh_so",
                                "bac_dat", "hoa_hong"]]
    chinh.columns = ["Mã CTV", "Họ tên", "Số đơn", "Doanh số", "Bậc đạt",
                     "Hoa hồng"]
    chinh = chinh.sort_values("Hoa hồng", ascending=False)
    chi_tiet = bang.reset_index()[["ma_ctv", "ho_ten"]
                                  + [c for c in bang.columns
                                     if c.startswith("phan_bac")]]
    chi_tiet.columns = (["Mã CTV", "Họ tên"]
                        + [f"Doanh số trong bậc {i + 1}"
                           for i in range(len(qd.BAC_THANG))])
    kiem_out = kiem[["ma_don", "ngay", "ma_ctv", "tien_hang", "giam_gia",
                     "trang_thai"]].copy()
    kiem_out["ngay"] = kiem_out["ngay"].dt.strftime("%d/%m/%Y %H:%M")
    kiem_out.columns = ["Mã đơn", "Ngày đặt", "Mã CTV", "Tiền hàng",
                        "Giảm giá", "Trạng thái"]
    ghi_chu = pd.DataFrame({"Quy định đã dùng": [
        f"Tháng tính: {qd.THANG}",
        "Doanh số = tiền hàng - giảm giá, chỉ đơn: "
        + ", ".join(qd.TRANG_THAI_TINH),
        "Bậc thang lũy tiến từng phần (đồng, tỷ lệ %):",
        *[f"  từ {tu:,} đến {'không giới hạn' if den is None else f'{den:,}'}"
          f": {t}%" for tu, den, t in qd.BAC_THANG],
        "Hoa hồng làm tròn xuống đồng; phí vận chuyển không tính.",
        "Dữ liệu giả lập, quy định chỉ là ví dụ.",
    ]})
    sheets = {"Hoa hồng": chinh, "Chi tiết bậc": chi_tiet,
              "Cần kiểm tra": kiem_out, "Ghi chú": ghi_chu}
    with pd.ExcelWriter(ten_file, engine="openpyxl") as xw:
        for ten, b in sheets.items():
            b.to_excel(xw, sheet_name=ten, index=False)
            ws = xw.sheets[ten]
            ws.freeze_panes = "C2" if ten in ("Hoa hồng", "Chi tiết bậc") else "A2"
            ws.auto_filter.ref = ws.dimensions
            for c in ws[1]:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = PatternFill("solid", fgColor="1F6F54")
                c.alignment = Alignment(horizontal="center", vertical="center",
                                        wrap_text=True)
            for i, cot in enumerate(b.columns, 1):
                dai = max([len(str(cot))] + [len(str(v)) for v in b[cot]])
                ws.column_dimensions[get_column_letter(i)].width = min(dai + 4, 60)
                if pd.api.types.is_integer_dtype(b[cot]) and cot not in ("Bậc đạt",):
                    for o in ws[get_column_letter(i)][1:]:
                        o.number_format = "#,##0"
        ws = xw.sheets["Hoa hồng"]
        vang = PatternFill("solid", fgColor="FFE699")
        for o in ws["E"][1:]:                 # tô vàng người đạt bậc cao nhất
            if o.value == len(qd.BAC_THANG):
                o.fill = vang
