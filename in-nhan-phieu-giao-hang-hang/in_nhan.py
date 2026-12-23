"""In hàng loạt nhãn giao hàng A6 từ các file xuất đơn trong một thư mục.
Cách chạy: python in_nhan.py [thư_mục_đơn]   (mặc định: don_hang)"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from cau_hinh import DONG_DIA_CHI_TOI_DA
from gop_don import doc_va_gop, gom_don
from mau_nhan import co_chu_vua, tao_pdf, tien, ve_duong_cat, ve_nhan

thu_muc = sys.argv[1] if len(sys.argv) > 1 else "don_hang"
print(f"Đọc thư mục {thu_muc}:")
_, dong = doc_va_gop(thu_muc)
cac_don = gom_don(dong)

nhap = tao_pdf()
nhap.add_page()                        # trang nháp, chỉ dùng để đo chữ
for d in cac_don:
    if not d["loi"]:
        d["co_chu"] = co_chu_vua(nhap, d["dia_chi"])
        if d["co_chu"] is None:
            d["loi"].append(f"địa chỉ quá dài, không vừa "
                            f"{DONG_DIA_CHI_TOI_DA} dòng ở cỡ chữ nhỏ nhất")
in_duoc = [d for d in cac_don if not d["loi"]]
can_xem = [d for d in cac_don if d["loi"]]

a6, a4 = tao_pdf(), tao_pdf("A4")
for i, d in enumerate(in_duoc):
    a6.add_page()                      # file 1: mỗi trang một nhãn A6
    ve_nhan(a6, d, 0, 0, i + 1, len(in_duoc))
    if i % 4 == 0:                     # file 2: 4 nhãn trên một tờ A4
        a4.add_page()
        ve_duong_cat(a4)
    ve_nhan(a4, d, 105 * (i % 2), 148.5 * (i % 4 // 2), i + 1, len(in_duoc))
a6.output("nhan_A6.pdf")
a4.output("nhan_4_tren_A4.pdf")

with open("doi_chieu.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Nhãn", "Mã đơn", "Người nhận", "SĐT", "Số món", "Thu hộ"])
    for i, d in enumerate(in_duoc, 1):
        w.writerow([i, d["ma"], d["ten"], d["sdt"],
                    sum(sl for sl, _ in d["hang"]), tien(d["thu_ho"])])
with open("can_xem.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã đơn", "Người nhận", "Lý do giữ lại"])
    w.writerows([d["ma"], d["ten"], "; ".join(d["loi"])] for d in can_xem)
Path("don_da_in.json").write_text(json.dumps(in_duoc, ensure_ascii=False),
                                  encoding="utf-8")

print(f"{len(cac_don)} đơn -> in {len(in_duoc)} nhãn, "
      f"giữ lại {len(can_xem)} đơn cần xem:")
for d in can_xem:
    print(f"  {d['ma']}: {'; '.join(d['loi'])}")
co = Counter(d["co_chu"] for d in in_duoc)
print("Cỡ chữ địa chỉ: " + ", ".join(f"cỡ {k}: {co[k]}"
                                     for k in sorted(co, reverse=True)))
print(f"nhan_A6.pdf       : {a6.pages_count} trang A6")
print(f"nhan_4_tren_A4.pdf: {a4.pages_count} trang A4 (4 nhãn mỗi trang)")
cod = [d for d in in_duoc if d["thu_ho"]]
print(f"Đơn thu hộ: {len(cod)}, tổng thu hộ "
      f"{tien(sum(d['thu_ho'] for d in cod))} đồng")
print(f"Đơn đã chuyển khoản: {len(in_duoc) - len(cod)}, không thu tiền")
