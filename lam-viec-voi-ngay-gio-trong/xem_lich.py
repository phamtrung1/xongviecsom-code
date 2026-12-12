"""In lịch nghỉ đã lập, đếm ngày làm việc từng tháng, vẽ lịch tháng 5 (HTML)."""
import calendar
import html
import json
from datetime import date

from lich_nghi import (DEN_NGAY, LICH_NGHI, NGAY_LAM_VIEC, TU_NGAY,
                       la_ngay_lam_viec, viet_ngay)

print(f"Lịch nghỉ từ {TU_NGAY:%d/%m/%Y} đến {DEN_NGAY:%d/%m/%Y}:")
for d in sorted(LICH_NGHI):
    if TU_NGAY <= d <= DEN_NGAY:
        print(f"  {viet_ngay(d):<22}{LICH_NGHI[d]}")

print("Số ngày làm việc từng tháng (Thứ Hai đến Thứ Sáu, trừ ngày nghỉ):")
cot = []
for thang in range(5, 9):
    so_ngay = calendar.monthrange(2027, thang)[1]
    ngay = [date(2027, thang, i) for i in range(1, so_ngay + 1)]
    trong_tuan = sum(d.weekday() in NGAY_LAM_VIEC for d in ngay)
    lam_viec = sum(la_ngay_lam_viec(d) for d in ngay)
    print(f"  Tháng {thang}: {so_ngay} ngày, {trong_tuan} ngày Thứ Hai"
          f" đến Thứ Sáu, {lam_viec} ngày làm việc")
    cot.append({"label": f"Tháng {thang}/2027", "value": lam_viec})
json.dump(cot, open("ngay_lam_viec_thang.json", "w", encoding="utf-8"),
          ensure_ascii=False)

# Lịch tháng 5/2027 dạng HTML: xanh = làm việc, xám = cuối tuần, cam = nghỉ
o = []
for tuan in calendar.Calendar(firstweekday=0).monthdatescalendar(2027, 5):
    dong = ""
    for d in tuan:
        if d.month != 5:
            dong += "<td class='ngoai'></td>"
            continue
        if d in LICH_NGHI:
            lop, ghi = "nghi", LICH_NGHI[d]
        elif d.weekday() not in NGAY_LAM_VIEC:
            lop, ghi = "tuan", ""
        else:
            lop, ghi = "lam", ""
        dong += (f"<td class='{lop}'><b>{d.day}</b>"
                 f"<small>{html.escape(ghi)}</small></td>")
    o.append(f"<tr>{dong}</tr>")
tieu_de = "".join(f"<th>{t}</th>" for t in
                  ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu",
                   "Thứ Bảy", "Chủ nhật"])
trang = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><style>
body{{margin:0;width:1400px;height:860px;background:#fff;color:#1d2b26;
font-family:Arial,Helvetica,sans-serif}} h1{{font-size:34px;margin:20px 32px 4px}}
p{{font-size:21px;margin:0 32px 14px;color:#55655f}}
table{{border-collapse:separate;border-spacing:6px;margin:0 26px;width:1348px}}
th{{background:#1F6F54;color:#fff;font-size:22px;padding:8px}}
td{{height:112px;vertical-align:top;padding:8px 10px;border-radius:6px;
font-size:18px}} td b{{display:block;font-size:30px;margin-bottom:4px}}
.lam{{background:#E2F0D9}} .tuan{{background:#E7E9E8;color:#6b7570}}
.nghi{{background:#F8CBAD}} .ngoai{{background:none}}
</style><h1>Bảng kết quả: lịch làm việc tháng 5/2027</h1>
<p>Do xem_lich.py tạo từ lịch nghỉ mẫu · xanh: ngày làm việc · xám: cuối tuần
· cam: lễ, nghỉ bù, nghỉ riêng của công ty giả định</p>
<table><tr>{tieu_de}</tr>{''.join(o)}</table>"""
open("lich_thang_5.html", "w", encoding="utf-8").write(trang)
print("Đã xuất: ngay_lam_viec_thang.json, lich_thang_5.html")
