"""Giả lập lỗi hay gặp: ai đó gõ lại cột Biên mong muốn trong ô định dạng
General, gõ 25 thay vì 25%. Ô trông giống nhau, nhưng giá trị gấp 100 lần."""
from openpyxl import load_workbook

wb = load_workbook("du_lieu/san_pham.xlsx")
ws = wb.active
doi = []
for dong in ws.iter_rows(min_row=2):
    o = dong[4]                                  # cột E: Biên mong muốn
    if o.value == 0.25:
        o.value, o.number_format = 25, "General"
        doi.append(dong[0].value)
wb.save("du_lieu/san_pham_nhap_tay.xlsx")
print("Đã tạo du_lieu/san_pham_nhap_tay.xlsx")
print(f"Gõ 25 thay vì 25% ở {len(doi)} dòng: {', '.join(doi)}")
