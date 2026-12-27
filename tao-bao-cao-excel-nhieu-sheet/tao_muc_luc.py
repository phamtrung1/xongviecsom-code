"""Thêm sheet Mục lục có liên kết bấm nhảy vào file báo cáo nhiều sheet."""
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from lien_ket import dat_lien_ket

MO_TA = {
    "Tổng hợp tháng": "Thu, chi và chênh lệch theo từng tháng",
    "Doanh thu": "Từng đơn hàng: ngày, tỉnh/thành, nhóm hàng",
    "Chi phí": "Các khoản chi theo nhóm chi phí",
    "Công nợ phải thu": "Hóa đơn còn nợ và hạn thanh toán",
    "Tồn kho": "Số lượng và giá vốn từng mã hàng",
    "Nhân sự": "Danh sách nhân viên theo phòng ban",
    "Hàng trả lại": "Đơn bị trả lại và lý do",
    "Ghi chú": "Kỳ báo cáo, đơn vị tiền, cách tính",
}
XANH = "1E6B52"
CAC_COT_TIEN = {"Doanh thu", "Chi phí", "Số tiền", "Còn nợ",
                "Đơn giá vốn", "Giá trị", "Thu trừ chi"}
TIEU_DE = PatternFill("solid", fgColor=XANH)


def co_cong_thuc(ws):
    return any(isinstance(o.value, str) and o.value.startswith("=")
               for dong in ws.iter_rows() for o in dong)


def dinh_dang_sheet(ws):
    """Định dạng một sheet dữ liệu, gắn liên kết quay về, trả về thông tin."""
    ct = co_cong_thuc(ws)
    if ct:                       # có công thức: không chèn dòng, để nguyên địa chỉ
        dong_td, cot_lk = 1, ws.max_column + 2
    else:
        ws.insert_rows(1, 2)     # chừa dòng 1 cho liên kết, dòng 2 để trống
        dong_td, cot_lk = 3, 1
    so_dong = ws.max_row - dong_td
    cac_cot = {o.column: o.value for o in ws[dong_td]}
    for o in ws[dong_td]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = TIEU_DE
        o.alignment = Alignment(horizontal="center", vertical="center")
    for dong in ws.iter_rows(min_row=dong_td + 1):
        for o in dong:
            if cac_cot.get(o.column) in CAC_COT_TIEN:
                o.number_format = "#,##0"
            elif hasattr(o.value, "year"):
                o.number_format = "dd/mm/yyyy"
    for so_cot, ten_cot in cac_cot.items():
        do_dai = max(len(str(o.value)) for o in ws[get_column_letter(so_cot)]
                     [dong_td - 1:] if o.value is not None)
        ws.column_dimensions[get_column_letter(so_cot)].width = min(do_dai + 5, 40)
    ws.freeze_panes = ws.cell(row=dong_td + 1, column=1)
    if not ct:
        ws.auto_filter.ref = f"A{dong_td}:{get_column_letter(ws.max_column)}{ws.max_row}"
    o_lk = ws.cell(row=1, column=cot_lk)
    dat_lien_ket(o_lk, "Mục lục", "← Về mục lục")
    ws.column_dimensions[get_column_letter(cot_lk)].width = max(
        ws.column_dimensions[get_column_letter(cot_lk)].width or 0, 16)
    ws.sheet_properties.tabColor = "5B7A8C"
    return {"dong": so_dong, "o_lk": o_lk.coordinate, "cong_thuc": ct}


wb = load_workbook("bao_cao_tho.xlsx")
ten_goc = list(wb.sheetnames)
thong_tin = {ten: dinh_dang_sheet(wb[ten]) for ten in ten_goc}

ml = wb.create_sheet("Mục lục", 0)
ml["A1"] = "MỤC LỤC BÁO CÁO QUÝ 3/2026"
ml["A1"].font = Font(bold=True, size=16, color=XANH)
ml["A2"] = "Công ty TNHH Thương mại Gia Phát (giả định) · dữ liệu mẫu"
ml["A2"].font = Font(italic=True, color="56665E")
for so_cot, chu in enumerate(["STT", "Sheet", "Nội dung", "Số dòng"], 1):
    o = ml.cell(row=4, column=so_cot, value=chu)
    o.font = Font(bold=True, color="FFFFFF")
    o.fill = TIEU_DE
for stt, ten in enumerate(ten_goc, 1):
    dong = 4 + stt
    ml.cell(row=dong, column=1, value=stt)
    dat_lien_ket(ml.cell(row=dong, column=2), ten, ten)
    ml.cell(row=dong, column=3, value=MO_TA[ten])
    ml.cell(row=dong, column=4, value=thong_tin[ten]["dong"]).number_format = "#,##0"
for chu_cot, rong in zip("ABCD", (6, 22, 46, 10)):
    ml.column_dimensions[chu_cot].width = rong
ml.sheet_properties.tabColor = XANH

for ws in wb.worksheets:          # chỉ để một sheet được chọn khi mở file
    ws.sheet_view.tabSelected = False
wb.active = 0
ml.sheet_view.tabSelected = True
wb.save("bao_cao_quy_3.xlsx")

print(f"Đã ghi bao_cao_quy_3.xlsx: {len(wb.sheetnames)} sheet "
      f"(1 mục lục + {len(ten_goc)} sheet dữ liệu)")
for ten in ten_goc:
    tt = thong_tin[ten]
    ghi_chu = "  (có công thức: không chèn dòng)" if tt["cong_thuc"] else ""
    print(f"  {ten:<17} liên kết quay về ở {tt['o_lk']}{ghi_chu}")
print(f"Liên kết đi: {len(ten_goc)} · liên kết quay về: {len(ten_goc)}")
print("Sheet được chọn khi mở:",
      [ws.title for ws in wb.worksheets if ws.sheet_view.tabSelected])
