"""Ghi 4 bảng tổng hợp ra Excel, mỗi sheet một câu hỏi + một biểu đồ Excel
thật (openpyxl.chart), tiêu đề biểu đồ nói luôn kết luận."""
import pandas as pd
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.marker import DataPoint

from tong_hop import doc_du_lieu, so, tong_hop

FILE = "bao_cao_doanh_thu.xlsx"
XAM, XANH, VANG = "BFBFBF", "1F6F54", "E3A21A"


def tieu_de(b):
    t, n, ch, c = b["thang"], b["nhom"], b["cua_hang"], b["chi_tieu"]
    pct = ch["Tăng giảm %"]
    return {
        "thang": f"2026 cao hơn 2025 ở {(t[2026] > t[2025]).sum()}/{len(t)}"
                 " tháng",
        "nhom": f"{n.index[0]} dẫn đầu, {so(n.iloc[0, 1])}% doanh thu",
        "cua_hang": f"{pct.idxmax()} tăng {so(pct.max())}%, "
                    f"{pct.idxmin()} "
                    + (f"giảm {so(-pct.min())}%" if pct.min() < 0
                       else f"tăng {so(pct.min())}%"),
        "chi_tieu": f"Đạt chỉ tiêu {(c['Đạt %'] >= 100).sum()}/{len(c)}"
                    " tháng năm 2026"}


def khung(bd, tieu, truc_y="triệu đồng", truc_x=None):
    bd.title, bd.style = tieu, 2
    bd.width, bd.height = 20, 10                  # cm
    bd.y_axis.title, bd.x_axis.title = truc_y, truc_x
    bd.y_axis.scaling.min = 0                     # trục giá trị luôn từ 0
    bd.y_axis.number_format = "#,##0"
    bd.x_axis.delete = bd.y_axis.delete = False   # đặt rõ: luôn hiện trục
    return bd


def to_mau(bd, *mau):
    for s, m in zip(bd.series, mau):
        s.graphicalProperties.solidFill = m
        s.graphicalProperties.line.solidFill = m


def ve(ws, cau, b, td):
    n = ws.max_row                                 # dòng 1 là tiêu đề cột
    ref = lambda c1, c2=None: Reference(ws, min_col=c1, max_col=c2 or c1,
                                        min_row=1, max_row=n)
    ten = Reference(ws, min_col=1, min_row=2, max_row=n)
    if cau == "thang":                             # đường: xu hướng theo tháng
        bd = khung(LineChart(), td, truc_x="Tháng")
        bd.add_data(ref(2, 3), titles_from_data=True)
        to_mau(bd, XAM, XANH)
        bd.series[1].graphicalProperties.line.width = 38100   # 3 pt
    elif cau == "nhom":                            # cột ngang, xếp lớn → nhỏ
        bd = khung(BarChart(), td)
        bd.type, bd.legend = "bar", None
        bd.add_data(ref(2), titles_from_data=True)
        bd.x_axis.scaling.orientation = "maxMin"   # nhóm lớn nhất nằm trên
        bd.dataLabels = DataLabelList(showVal=True)
        to_mau(bd, XANH)
    elif cau == "cua_hang":                        # cột cụm: 2025 cạnh 2026
        bd = khung(BarChart(), td)
        bd.add_data(ref(2, 3), titles_from_data=True)
        to_mau(bd, XAM, XANH)
    else:                                          # cột thực tế + đường chỉ tiêu
        bd = khung(BarChart(), td, truc_x="Tháng 2026")
        bd.add_data(ref(2), titles_from_data=True)
        to_mau(bd, XANH)
        for i, dat in enumerate(b["chi_tieu"]["Đạt %"]):
            if dat < 100:                          # tháng hụt: tô màu vàng
                diem = DataPoint(idx=i)
                diem.graphicalProperties.solidFill = VANG
                bd.series[0].dPt.append(diem)
        duong = LineChart()
        duong.add_data(ref(3), titles_from_data=True)
        to_mau(duong, "C55A11")
        bd += duong                                # gộp hai biểu đồ, chung trục
    bd.set_categories(ten)
    ws.add_chart(bd, "G2")
    return type(bd).__name__


if __name__ == "__main__":
    b = tong_hop(doc_du_lieu())
    td = tieu_de(b)
    sheet = {"thang": "1 Xu hướng", "nhom": "2 Nhóm hàng",
             "cua_hang": "3 Cửa hàng", "chi_tieu": "4 Chỉ tiêu"}
    with pd.ExcelWriter(FILE, engine="openpyxl") as xw:
        for cau, ten in sheet.items():
            b[cau].to_excel(xw, sheet_name=ten)
            ws = xw.sheets[ten]
            ws.column_dimensions["A"].width = 20
            loai = ve(ws, cau, b, td[cau])
            print(f"{ten:<12}{loai:<10}{td[cau]}")
    print(f"Đã ghi {FILE}: 4 sheet, mỗi sheet 1 bảng + 1 biểu đồ")
