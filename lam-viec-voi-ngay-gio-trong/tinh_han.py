"""Tính hạn chót theo ngày làm việc cho cả sổ hồ sơ, xếp trạng thái."""
import csv
import html
from collections import Counter
from datetime import date, timedelta

from lich_nghi import (cong_ngay_lam_viec, dem_ngay_lam_viec, doc_ngay,
                       viet_ngay)

FILE = "du_lieu/so_ho_so_T5_2027.csv"
BAO_CAO = date(2027, 5, 31)                     # ngày lập báo cáo, cố định
HAN = {"Đề nghị thanh toán": 3, "Tạm ứng": 2, "Hợp đồng mua hàng": 5}

with open(FILE, encoding="utf-8-sig") as f:
    so = list(csv.DictReader(f))

ket_qua, loi, khac_cach = [], [], []
for r in so:
    try:
        nhan = doc_ngay(r["Ngày nhận"])
        xong = doc_ngay(r["Ngày xong"]) if r["Ngày xong"] else None
    except ValueError as e:
        loi.append((r["Mã hồ sơ"], r["Ngày nhận"], r["Ngày xong"], e))
        continue
    n = HAN[r["Loại"]]
    han = cong_ngay_lam_viec(nhan, n)
    if xong:
        tre = dem_ngay_lam_viec(han, xong)
        tt = f"Trễ {tre} ngày" if tre else "Đúng hạn"
    elif BAO_CAO > han:
        tt = f"Quá hạn {dem_ngay_lam_viec(han, BAO_CAO)} ngày, chưa xong"
    else:
        tt = f"Đang làm, còn {dem_ngay_lam_viec(BAO_CAO, han)} ngày"
    # Cách cộng ngày lịch: hạn sai và trạng thái có thể sai theo
    han_lich = nhan + timedelta(days=n)
    if han_lich != han:
        tre_lich = (xong or BAO_CAO) > han_lich
        khac_cach.append((r["Mã hồ sơ"], nhan, n, han_lich, han, tre_lich,
                          tt))
    ket_qua.append({"Mã hồ sơ": r["Mã hồ sơ"], "Bộ phận": r["Bộ phận"],
                    "Loại": r["Loại"], "Ngày nhận": viet_ngay(nhan),
                    "Hạn chót": viet_ngay(han),
                    "Ngày xong": f"{xong:%d/%m/%Y}" if xong else "",
                    "Trạng thái": tt})

print(f"Đọc {len(so)} hồ sơ từ {FILE}")
print(f"Ngày báo cáo: {viet_ngay(BAO_CAO)}")
print(f"Bỏ qua {len(loi)} dòng có ngày không đọc được:")
for ma, a, b, e in loi:
    print(f"  {ma}  nhận '{a}'  xong '{b}'\n    -> {e}")

nhom = Counter(k["Trạng thái"].split()[0] for k in ket_qua)
print(f"Đã tính hạn cho {len(ket_qua)} hồ sơ:")
print(f"  Đúng hạn: {nhom['Đúng']} | Trễ: {nhom['Trễ']} | "
      f"Quá hạn chưa xong: {nhom['Quá']} | Đang làm: {nhom['Đang']}")
tre_bp = Counter(k["Bộ phận"] for k in ket_qua
                 if k["Trạng thái"].startswith(("Trễ", "Quá")))
print("  Trễ hoặc quá hạn theo bộ phận:",
      ", ".join(f"{b} {s}" for b, s in tre_bp.most_common()))

print("Cần đôn đốc (chưa xong):")
for k in ket_qua:
    if not k["Ngày xong"]:
        print(f"  {k['Mã hồ sơ']} {k['Bộ phận']:<9} hạn {k['Hạn chót']:<22}"
              f"{k['Trạng thái']}")

oan = [x for x in khac_cach if x[5] and x[6] == "Đúng hạn"]
sot = [x for x in khac_cach if not x[5] and x[6].startswith(("Trễ", "Quá"))]
print(f"Nếu cộng ngày lịch: {len(khac_cach)}/{len(ket_qua)} hồ sơ sai hạn,")
print(f"  {len(oan)} hồ sơ bị báo trễ oan, {len(sot)} hồ sơ trễ bị bỏ sót")

with open("ket_qua_han.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(ket_qua[0]))
    w.writeheader()
    w.writerows(ket_qua)
with open("so_sanh_cach_tinh.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Hồ sơ", "Ngày nhận", "Hạn", "Cộng ngày lịch",
                "Ngày làm việc", "Kết quả thật"])
    khac = [x for x in khac_cach if x not in oan]
    for ma, nhan, n, a, b, _, tt in oan[:4] + khac[:3]:
        w.writerow([ma, viet_ngay(nhan), f"{n} ngày", viet_ngay(a),
                    viet_ngay(b), tt])
        print(f"  {ma} nhận {nhan:%d/%m} hạn {n}: lịch {a:%d/%m} |"
              f" làm việc {b:%d/%m} | {tt}")

# Bảng xem trước (HTML) 14 hồ sơ có trạng thái đáng chú ý trước
uu_tien = sorted(ket_qua, key=lambda k: (not k["Trạng thái"].startswith(
    ("Quá", "Trễ")), k["Mã hồ sơ"]))[:14]
MAU = {"Quá": "cam", "Trễ": "vang", "Đúng": "", "Đang": "xanh"}


def o(k, c):
    lop = MAU[k[c].split()[0]] if c == "Trạng thái" else ""
    return f"<td class='{lop}'>{html.escape(k[c])}</td>"


dau = "".join(f"<th>{html.escape(c)}</th>" for c in ket_qua[0])
than = "".join("<tr>" + "".join(o(k, c) for c in k) + "</tr>"
               for k in uu_tien)
open("bang_han_xem.html", "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="vi"><meta charset="utf-8"><style>body{{margin:0;width:1600px;
height:760px;overflow:hidden;background:#fff;color:#1d2b26;
font-family:Arial,Helvetica,sans-serif}} h1{{font-size:30px;margin:18px 28px 4px}}
p{{font-size:20px;margin:0 28px 12px;color:#55655f}}
table{{border-collapse:collapse;margin:0 28px;width:1544px}}
th{{background:#1F6F54;color:#fff;font-size:20px;padding:7px 8px}}
td{{font-size:20px;padding:6px 9px;border-bottom:1px solid #d9e2dd;
white-space:nowrap}} tr:nth-child(even) td{{background:#f4f8f6}}
td.cam{{background:#F8CBAD!important}} td.vang{{background:#FFE699!important}}
td.xanh{{background:#DDEBF7!important}}</style>
<h1>Bảng kết quả: ket_qua_han.csv (14/{len(ket_qua)} hồ sơ, trễ và quá hạn
lên đầu)</h1><p>Dữ liệu giả lập · báo cáo ngày {BAO_CAO:%d/%m/%Y} · cam: quá
hạn chưa xong · vàng: xong nhưng trễ</p><table><tr>{dau}</tr>{than}</table>""")
print("Đã xuất: ket_qua_han.csv (mở được bằng Excel), so_sanh_cach_tinh.csv,")
print("  bang_han_xem.html")
