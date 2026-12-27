"""Đọc lại file báo cáo đã có mục lục, đối chiếu với file thô, xuất dữ liệu hình.

Mọi con số trên hình trong video đều lấy từ file bao_cao_quy_3.xlsx thật.
"""
import csv
import json
from pathlib import Path

from openpyxl import load_workbook

from lien_ket import tach_dia_chi

tho = load_workbook("bao_cao_tho.xlsx")
moi = load_workbook("bao_cao_quy_3.xlsx")
ml = moi["Mục lục"]


def so_vn(n):
    return f"{n:,}".replace(",", ".")


# 1) Đọc bảng mục lục từ chính file báo cáo
hang = []
for dong in range(5, ml.max_row + 1):
    o = ml.cell(row=dong, column=2)
    if o.hyperlink:
        hang.append([ml.cell(row=dong, column=1).value, o.value,
                     ml.cell(row=dong, column=3).value,
                     ml.cell(row=dong, column=4).value,
                     tach_dia_chi(o.hyperlink.location)[0]])
print(f"Mục lục có {len(hang)} dòng, mỗi dòng một liên kết")

# 2) Đối chiếu số dòng và tổng tiền giữa file thô và file mới
khop = 0
for stt, ten, _, so_dong, dich in hang:
    ws = moi[dich]
    dong_td = 1 if ten == "Tổng hợp tháng" else 3
    if so_dong == ws.max_row - dong_td == tho[ten].max_row - 1:
        khop += 1
print(f"Số dòng trên mục lục khớp từng sheet: {khop}/{len(hang)}")


def tong_cot(wb, ten_sheet, ten_cot, dong_td):
    ws = wb[ten_sheet]
    cot = [o.column for o in ws[dong_td] if o.value == ten_cot][0]
    return sum(ws.cell(row=r, column=cot).value
               for r in range(dong_td + 1, ws.max_row + 1))


truoc = tong_cot(tho, "Doanh thu", "Doanh thu", 1)
sau = tong_cot(moi, "Doanh thu", "Doanh thu", 3)
print(f"Tổng doanh thu file thô : {so_vn(truoc)} đ")
print(f"Tổng doanh thu sau chèn : {so_vn(sau)} đ -> "
      f"{'khớp' if truoc == sau else 'LỆCH'}")
so_lk = sum(1 for ws in moi.worksheets for d in ws.iter_rows()
            for o in d if o.hyperlink)
print(f"Tổng số liên kết trong file: {so_lk}")

# 3) Dữ liệu cho hình
with open("bang_muc_luc.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["STT", "Sheet", "Nội dung", "Số dòng"])
    for stt, ten, mo_ta, so_dong, _ in hang:
        ghi.writerow([stt, ten, mo_ta, so_vn(so_dong)])
Path("cot_so_dong.json").write_text(json.dumps(
    [{"label": ten, "value": so_dong} for _, ten, _, so_dong, _ in hang],
    ensure_ascii=False))

dong_html = "".join(
    f"<tr><td class=so>{stt}</td><td><span class=lk>{ten}</span></td>"
    f"<td>{mo_ta}</td><td class=so>{so_vn(so_dong)}</td></tr>"
    for stt, ten, mo_ta, so_dong, _ in hang)
html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>
body {{ margin: 0; background: #F3F6F4; color: #18261F;
        font-family: "Helvetica Neue", Arial, sans-serif; }}
.khung {{ padding: 34px 44px; }}
h1 {{ font-size: 36px; margin: 0 0 6px; }}
.phu {{ font-size: 21px; color: #56665E; margin-bottom: 22px; }}
.so-lieu {{ display: flex; gap: 18px; margin-bottom: 22px; }}
.o {{ flex: 1; background: #fff; border-radius: 14px; padding: 14px 22px;
      border: 1px solid #DCE5E0; }}
.o b {{ display: block; font-size: 34px; color: #1E6B52; }}
.o span {{ font-size: 19px; color: #56665E; }}
.the {{ background: #fff; border-radius: 14px; padding: 14px 22px;
        border: 1px solid #DCE5E0; }}
table {{ border-collapse: collapse; font-size: 22px; width: 100%; }}
th {{ text-align: left; color: #fff; background: #1E6B52; padding: 8px; }}
td {{ padding: 7px 8px; border-bottom: 1px solid #EDF1EF; }}
.so {{ text-align: right; }}
.lk {{ color: #0563C1; text-decoration: underline; }}
</style></head><body><div class="khung">
<h1>Bảng kết quả: mục lục báo cáo quý 3/2026</h1>
<div class="phu">Đọc lại từ sheet Mục lục của bao_cao_quy_3.xlsx
· dữ liệu mẫu (giả lập)</div>
<div class="so-lieu">
<div class="o"><b>{len(moi.sheetnames)}</b><span>Sheet trong file</span></div>
<div class="o"><b>{so_lk}</b><span>Liên kết bấm nhảy</span></div>
<div class="o"><b>{khop}/{len(hang)}</b><span>Số dòng khớp từng sheet</span></div>
</div>
<div class="the"><table><tr><th>STT</th><th>Sheet</th><th>Nội dung</th>
<th>Số dòng</th></tr>{dong_html}</table></div>
</div></body></html>"""
Path("muc_luc.html").write_text(html)

truoc_cay = ["bao-cao-quy-3/", "├── bao_cao_tho.xlsx   8 sheet, 0 liên kết",
             "├── tao_muc_luc.py", "└── lien_ket.py"]
sau_cay = ["bao-cao-quy-3/", "├── bao_cao_tho.xlsx   giữ nguyên",
           "├── bao_cao_quy_3.xlsx",
           f"│   ├── Mục lục        {len(hang)} liên kết đi"]
sau_cay += [f"│   └── {len(hang)} sheet dữ liệu, mỗi sheet 1 liên kết về",
            "├── tao_muc_luc.py", "└── lien_ket.py"]
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc_cay, "after": sau_cay}, ensure_ascii=False,
               indent=1))
print("Đã xuất: bang_muc_luc.csv, cot_so_dong.json, muc_luc.html,")
print("         cay_thu_muc.json")
