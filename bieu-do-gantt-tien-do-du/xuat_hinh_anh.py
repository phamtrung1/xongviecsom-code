"""Đọc lại file Excel vừa tạo để kiểm tra, rồi xuất dữ liệu cho hình ảnh.

Mọi con số trên hình trong video đều lấy từ file tien_do_du_an.xlsx thật.
"""
import csv
import json
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from lich import MAU, NGAY_BAO_CAO

FILE = "tien_do_du_an.xlsx"
wb = load_workbook(FILE)
lich = pd.read_excel(FILE, sheet_name="Lịch")
gt = wb["Gantt"]
print(f"Đọc lại {FILE}: {len(wb.sheetnames)} sheet ({', '.join(wb.sheetnames)})")

# ---------- Kiểm tra chéo: ô tô màu trên Gantt phải khớp bảng Lịch
MA_MAU = {v: k for k, v in MAU.items()}
cot_ngay = [c for c in range(7, gt.max_column + 1) if gt.cell(2, c).value]
ngay_cua_cot = {c: pd.Timestamp(gt.cell(2, c).value) for c in cot_ngay}
so_o, sai = 0, []
the = {}                                  # mã việc -> các ô: (ngày, màu)
for i, r in enumerate(lich.itertuples(), 3):
    o_to = []
    for c in cot_ngay:
        mau = MA_MAU.get(str(gt.cell(i, c).fill.fgColor.rgb)[-6:])
        if mau in ("xong", "ke_hoach", "tre"):
            o_to.append((ngay_cua_cot[c], mau))
    so_o += len(o_to)
    mong_doi = list(pd.bdate_range(r[5], r[6]))
    if [n for n, _ in o_to] != mong_doi:
        sai.append(r[1])
    the[r[1]] = o_to
tong_ngay = int(lich["Số ngày"].sum())
ket_qua = "khớp" if not sai and so_o == tong_ngay else f"LỆCH: {sai}"
print(f"Kiểm tra Gantt: {so_o} ô tô màu, tổng số ngày kế hoạch "
      f"{tong_ngay} -> {ket_qua}")
mau_dem = pd.Series([m for o in the.values() for _, m in o]).value_counts()
print(f"  đã làm {mau_dem.get('xong', 0)} ô, chưa làm "
      f"{mau_dem.get('ke_hoach', 0)} ô, phần trễ {mau_dem.get('tre', 0)} ô")

# ---------- Biểu đồ cột: số ngày công theo người
theo_nguoi = (lich.groupby("Người phụ trách")["Số ngày"].sum()
              .sort_values(ascending=False))
cot = [{"label": ten, "value": int(v)} for ten, v in theo_nguoi.items()]
Path("cot_nguoi.json").write_text(json.dumps(cot, ensure_ascii=False))
print("Số ngày việc theo người: "
      + " | ".join(f"{c['label']} {c['value']}" for c in cot))

# ---------- Hai bảng kết quả (CSV)
dmy = lambda t: pd.Timestamp(t).strftime("%d/%m/%Y")              # noqa: E731
can_xu_ly = lich[lich["Trạng thái"].isin(["Trễ hạn", "Quá ngày bắt đầu"])]
with open("viec_can_xu_ly.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Mã", "Công việc", "Người", "Hạn", "% xong", "Trạng thái"])
    for r in can_xu_ly.itertuples():
        ghi.writerow([r[1], r[2], r[3], dmy(r[6]), f"{r[7]:.0f}%", r[10]])
gang = lich[lich["Đường găng"] == "x"]
with open("duong_gang.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Mã", "Công việc", "Người", "Bắt đầu", "Kết thúc"])
    for r in gang.itertuples():
        ghi.writerow([r[1], r[2], r[3], dmy(r[5]), dmy(r[6])])
print(f"Việc cần xử lý: {len(can_xu_ly)} | việc trên đường găng: {len(gang)}")

# ---------- Trang HTML: Gantt đọc lại từ file Excel (để chụp hình)
hom_nay = pd.Timestamp(NGAY_BAO_CAO)
dong_html = []
for i, r in enumerate(lich.itertuples(), 3):
    mau_o = dict(the[r[1]])
    o = []
    for c in cot_ngay:
        ngay = ngay_cua_cot[c]
        lop = mau_o.get(ngay) or ("cn" if ngay.weekday() >= 5 else "")
        if ngay == hom_nay and not lop:
            lop = "nay"
        o.append(f"<td class='{lop}'></td>")
    dam = " class=g" if r[9] == "x" else ""
    dong_html.append(f"<tr><td class=ma>{r[1]}</td><td{dam}>{r[2]}</td>"
                     f"<td class=ng>{r[3]}</td>{''.join(o)}</tr>")
dong_thang = "".join(
    f"<th class=t>{'Th' + str(ngay_cua_cot[c].month) if ngay_cua_cot[c].day == 1 or c == cot_ngay[0] else ''}</th>"
    for c in cot_ngay)
dong_ngay = "".join(
    f"<th class='n{' nay' if ngay_cua_cot[c] == hom_nay else ''}'>"
    f"{ngay_cua_cot[c].day}</th>" for c in cot_ngay)
ket_thuc = lich["Kết thúc"].max()
n_tre = int((lich["Trạng thái"] == "Trễ hạn").sum())
html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>
body {{ margin: 0; background: #F3F6F4; color: #18261F;
        font-family: "Helvetica Neue", Arial, sans-serif; }}
.khung {{ padding: 26px 34px; }}
h1 {{ font-size: 32px; margin: 0 0 4px; }}
.phu {{ font-size: 19px; color: #56665E; margin-bottom: 16px; }}
.so-lieu {{ display: flex; gap: 16px; margin-bottom: 16px; }}
.o {{ flex: 1; background: #fff; border-radius: 12px; padding: 10px 18px;
      border: 1px solid #DCE5E0; }}
.o b {{ display: block; font-size: 28px; color: #1E6B52; }}
.o span {{ font-size: 17px; color: #56665E; }}
table {{ border-collapse: collapse; background: #fff; font-size: 17px; }}
td, th {{ height: 29px; padding: 0; border: 1px solid #EDF1EF; }}
td.ma, td.ng {{ padding: 0 8px; white-space: nowrap; color: #56665E; }}
td.g {{ font-weight: 700; }}
td:nth-child(2) {{ padding: 0 8px; white-space: nowrap; width: 290px; }}
th.t {{ font-size: 13px; text-align: left; background: #fff; border: 0;
        width: 23px; min-width: 23px; }}
th.n {{ font-size: 12px; color: #56665E; width: 23px; min-width: 23px; }}
td.xong {{ background: #{MAU['xong']}; }}
td.ke_hoach {{ background: #{MAU['ke_hoach']}; }}
td.tre {{ background: #{MAU['tre']}; }}
td.cn {{ background: #{MAU['cuoi_tuan']}; }}
td.nay {{ background: #FFF1CC; }}
th.nay {{ background: #{MAU['hom_nay']}; color: #18261F; font-weight: 700; }}
.chu {{ display: flex; gap: 22px; margin-top: 12px; font-size: 17px; }}
.chu i {{ display: inline-block; width: 18px; height: 14px;
          vertical-align: -2px; margin-right: 6px; }}
</style></head><body><div class="khung">
<h1>Bảng kết quả: Gantt mở cửa hàng thứ hai</h1>
<div class="phu">Đọc lại từ {FILE} · ngày báo cáo {hom_nay:%d/%m/%Y}
· dữ liệu mẫu (giả lập)</div>
<div class="so-lieu">
<div class="o"><b>{ket_thuc:%d/%m/%Y}</b><span>Ngày khai trương dự kiến</span></div>
<div class="o"><b>{len(gang)} việc</b><span>Nằm trên đường găng (chữ đậm)</span></div>
<div class="o"><b>{n_tre} việc</b><span>Trễ hạn tại ngày báo cáo</span></div>
</div>
<table><tr><th></th><th></th><th></th>{dong_thang}</tr>
<tr><th>Mã</th><th style="text-align:left;padding-left:8px">Công việc</th>
<th>Người</th>{dong_ngay}</tr>
{''.join(dong_html)}</table>
<div class="chu"><span><i style="background:#{MAU['xong']}"></i>Đã làm</span>
<span><i style="background:#{MAU['ke_hoach']}"></i>Kế hoạch</span>
<span><i style="background:#{MAU['tre']}"></i>Phần còn lại của việc trễ</span>
<span><i style="background:#{MAU['hom_nay']}"></i>Ngày báo cáo</span></div>
</div></body></html>"""
Path("gantt.html").write_text(html)

# ---------- Cây thư mục trước / sau khi chạy
truoc = ["gantt-du-an/", "├── cong_viec.xlsx     bảng công việc (14 dòng)",
         "├── lich.py            hàm đọc bảng, xếp lịch",
         "└── tao_gantt.py       script chính"]
sau = ["gantt-du-an/", "├── cong_viec.xlsx     giữ nguyên, không sửa",
       "├── lich.py", "├── tao_gantt.py", "└── tien_do_du_an.xlsx"]
for k, ten in enumerate(wb.sheetnames):
    nhanh = "└" if k == len(wb.sheetnames) - 1 else "├"
    sau.append(f"    {nhanh}── {ten}")
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False, indent=1))
print("Đã xuất: cot_nguoi.json, viec_can_xu_ly.csv, duong_gang.csv,")
print("         gantt.html, cay_thu_muc.json")
