"""Thao tác 9-10: ghi nhiều sheet, thêm sheet vào file có sẵn, định dạng."""
import openpyxl
import pandas as pd
from openpyxl.styles import Font, PatternFill

from doc_quy import doc_quy

quy = doc_quy("du_lieu/xuat_kho_Q3_2026.xlsx")
tong = f"{quy['Thành tiền'].sum():,.0f}".replace(",", ".")
print(f"Đọc sạch cả quý: {len(quy)} dòng, {quy['Số phiếu'].nunique()} phiếu,"
      f" tổng {tong} đ")

# [9a] Quên index=False: số thứ tự dòng của pandas bị ghi thành một cột thừa
quy.head(3).to_excel("thu_index.xlsx")
print("[9] Ghi mặc định rồi đọc lại, cột đầu:",
      list(pd.read_excel("thu_index.xlsx").columns[:3]))

# [9b] Ghi nhiều bảng vào nhiều sheet của CÙNG một file
pb = (quy.groupby("Phòng ban")
      .agg(**{"Số phiếu": ("Số phiếu", "nunique"),
              "Thành tiền": ("Thành tiền", "sum")})
      .sort_values("Thành tiền", ascending=False).reset_index())
thang = (quy.groupby("Sheet", sort=False)["Thành tiền"].sum().reset_index()
         .rename(columns={"Sheet": "Tháng"}))
chi_tiet = quy.drop(columns="Sheet").assign(Ngày=quy["Ngày"].dt.date)
with pd.ExcelWriter("bao_cao_Q3.xlsx") as w:
    pb.to_excel(w, sheet_name="Theo phòng ban", index=False)
    thang.to_excel(w, sheet_name="Theo tháng", index=False)
    chi_tiet.to_excel(w, sheet_name="Chi tiết", index=False)
print("    index=False, 3 sheet:",
      ", ".join(pd.ExcelFile("bao_cao_Q3.xlsx").sheet_names))

# [10a] Thêm sheet vào file đã có: mode="a", engine openpyxl
top = (quy.groupby("Mặt hàng")["Thành tiền"].sum().nlargest(5).reset_index())
try:
    with pd.ExcelWriter("bao_cao_Q3.xlsx", mode="a", engine="openpyxl") as w:
        top.to_excel(w, sheet_name="Theo tháng", index=False)
except ValueError as loi:
    print("[10] Ghi vào sheet đã có -> ValueError:",
          str(loi)[:str(loi).find(" and")])
with pd.ExcelWriter("bao_cao_Q3.xlsx", mode="a", engine="openpyxl",
                    if_sheet_exists="replace") as w:
    top.to_excel(w, sheet_name="Top mặt hàng", index=False)

# [10b] Định dạng bằng openpyxl: tiêu đề, cố định dòng đầu, độ rộng, số tiền
wb = openpyxl.load_workbook("bao_cao_Q3.xlsx")
for ws in wb.worksheets:
    for o in ws[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor="1F6F54")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for cot in ws.columns:
        ws.column_dimensions[cot[0].column_letter].width = max(
            len(str(o.value or "")) for o in cot) + 3
        if cot[0].value in ("Thành tiền", "Đơn giá"):
            for o in cot[1:]:
                o.number_format = "#,##0"
        if cot[0].value == "Ngày":
            for o in cot[1:]:
                o.number_format = "DD/MM/YYYY"
wb.save("bao_cao_Q3.xlsx")
print("     Sau mode='a':", ", ".join(wb.sheetnames))
