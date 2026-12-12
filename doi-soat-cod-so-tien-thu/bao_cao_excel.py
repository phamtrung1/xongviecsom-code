"""Ghi báo cáo đối soát ra Excel: 3 sheet, định dạng tiền, tô màu dòng."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

VIEC_CAN_LAM = {
    "Thu thiếu": "Hỏi khách nhận một phần? Đòi tiền hoặc nhận lại hàng",
    "Trùng dòng": "Đề nghị hoàn phí bị trừ hai lần",
    "Chưa có trong bảng kê": "Theo dõi kỳ sau, quá hạn thì hỏi lại",
    "Mã lạ": "Hỏi mã đơn thật, có thể gõ nhầm",
    "Hoàn hàng": "Kiểm hàng hoàn về kho, đối chiếu phí hoàn",
    "Thu thừa": "Kiểm tra lại giá đơn",
}
MAU = {"Thu thiếu": "F8CBAD", "Trùng dòng": "F8CBAD",
       "Chưa có trong bảng kê": "FFE699", "Mã lạ": "FFE699",
       "Hoàn hàng": "D9D9D9", "Thu thừa": "BDD7EE"}
COT = ["Mã chuẩn", "Mã đơn shop", "Mã vận đơn", "Trạng thái", "Tiền COD",
       "Tiền thu hộ", "Phí vận chuyển", "Phí hoàn", "Thực trả",
       "Chênh lệch", "Kết quả"]
TIEN = {"Tiền COD", "Tiền thu hộ", "Phí vận chuyển", "Phí hoàn",
        "Thực trả", "Chênh lệch", "Số tiền (đồng)"}


def ghi_bao_cao(duong_dan, ghep, trung, tong_hop):
    thu_tu = {k: i for i, k in enumerate(VIEC_CAN_LAM)}
    chi_tiet = ghep[COT].assign(
        _x=ghep["Kết quả"].map(thu_tu).fillna(99)).sort_values(
        ["_x", "Mã chuẩn"]).drop(columns="_x")
    trung = trung.assign(**{"Kết quả": "Trùng dòng"})
    can_xu_ly = pd.concat([chi_tiet[chi_tiet["Kết quả"] != "Khớp"],
                           trung[[c for c in COT if c in trung]]])
    can_xu_ly = can_xu_ly.assign(
        _x=can_xu_ly["Kết quả"].map(thu_tu)).sort_values(
        ["_x", "Mã chuẩn"]).drop(columns="_x")
    can_xu_ly["Việc cần làm"] = can_xu_ly["Kết quả"].map(VIEC_CAN_LAM)
    dem = ghep["Kết quả"].value_counts().rename_axis("Kết quả")
    dem = dem.reset_index(name="Số dòng")
    dem.loc[len(dem)] = ["Trùng dòng (đã tách)", len(trung)]
    tien = pd.DataFrame(tong_hop, columns=["Khoản", "Số tiền (đồng)"])

    with pd.ExcelWriter(duong_dan, engine="openpyxl") as xw:
        dem.to_excel(xw, sheet_name="Tổng hợp", index=False)
        tien.to_excel(xw, sheet_name="Tổng hợp", index=False,
                      startrow=len(dem) + 2)
        can_xu_ly.to_excel(xw, sheet_name="Cần xử lý", index=False)
        chi_tiet.to_excel(xw, sheet_name="Chi tiết", index=False)
        for ws in xw.book.worksheets:
            dinh_dang(ws)


def dinh_dang(ws):
    dam = Font(bold=True)
    ws.freeze_panes = "A2"
    cot_ket_qua = None
    for o in ws[1]:
        o.font = dam
        if o.value == "Kết quả":
            cot_ket_qua = o.column
    for hang in ws.iter_rows(min_row=2):
        for o in hang:
            ten = ws.cell(1, o.column).value
            if ten in TIEN or isinstance(o.value, (int, float)):
                o.number_format = "#,##0"
            if o.value in ("Khoản", "Số tiền (đồng)"):
                o.font = dam
        if cot_ket_qua and hang[cot_ket_qua - 1].value in MAU:
            mau = PatternFill("solid", fgColor=MAU[hang[cot_ket_qua - 1].value])
            for o in hang:
                o.fill = mau
    for i, cot in enumerate(ws.columns, 1):
        rong = max(len(str(o.value or "")) for o in cot)
        ws.column_dimensions[get_column_letter(i)].width = min(rong + 3, 55)
    if ws.title != "Tổng hợp":
        ws.auto_filter.ref = ws.dimensions
