"""So kết quả công thức gốc với một bản viết lại, trên từng dòng.

Chạy: python so_sanh.py ai_viet   (hoặc da_sua, dan_tu_chat)
Thoát mã 1 nếu có dòng lệch hoặc công thức không đọc được.
"""
import csv
import sys

import excel_mini as em
from bang import doc_bang, tao_ca_bien, tien
from cong_thuc import CAC_BAN, GOC, TEN_BAN

ten_moi = sys.argv[1] if len(sys.argv) > 1 else "da_sua"
print(f"So sánh: công thức gốc  với  bản {TEN_BAN[ten_moi]}")
try:
    cay_goc, cay_moi = em.doc(GOC), em.doc(CAC_BAN[ten_moi])
except em.LoiCongThuc as e:
    print(f"DỪNG: không đọc được công thức. {e}")
    sys.exit(1)


def trieu(x):
    return f"{x / 1e6:g}".replace(".", ",")


def chay(dong_list):
    lech = []
    tong_goc = tong_moi = 0
    for d in dong_list:
        kq_goc, _ = em.tinh(cay_goc, d)
        kq_moi, _ = em.tinh(cay_moi, d)
        if isinstance(kq_goc, float):
            tong_goc += kq_goc
        if isinstance(kq_moi, float):
            tong_moi += kq_moi
        if kq_goc != kq_moi:
            lech.append((d, kq_goc, kq_moi))
    return lech, tong_goc, tong_moi


bang = doc_bang()
lech_bang, tong_goc, tong_moi = chay(bang)
ca_bien = tao_ca_bien()
lech_bien, _, _ = chay(ca_bien)

print(f"Bảng thưởng quý 3: {len(bang)} dòng, lệch {len(lech_bang)} dòng")
print(f"Ca biên tự sinh:   {len(ca_bien)} ca, lệch {len(lech_bien)} ca")
print(f"Tổng thưởng gốc:     {tien(tong_goc):>15} đồng")
print(f"Tổng thưởng bản mới: {tien(tong_moi):>15} đồng")
chenh = tong_moi - tong_goc
print(f"Chênh lệch:          {('+' if chenh > 0 else '') + tien(chenh):>15} đồng")

with open(f"lech_{ten_moi}.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã", "Doanh số", "Chỉ tiêu", "% đạt", "Nghỉ KP",
                "Thâm niên", "Thưởng gốc", "Thưởng bản mới"])
    for d, a, b in lech_bang + lech_bien:
        w.writerow([d["A"], tien(d["D"]), tien(d["E"]),
                    f"{d['D'] / d['E'] * 100:.0f}%".replace(".", ","),
                    d["F"], d["G"], tien(a), tien(b)])

if lech_bang or lech_bien:
    print("Vài dòng lệch (DS = doanh số, CT = chỉ tiêu, triệu đồng):")
    for d, a, b in (lech_bang + lech_bien)[:5]:
        print(f"  {d['A']}: DS {trieu(d['D'])} / CT {trieu(d['E'])}, "
              f"nghỉ {d['F']}, TN {d['G']}: gốc {tien(a)}, mới {tien(b)}")
    print(f"KẾT LUẬN: CHƯA THAY ĐƯỢC. Xem đủ trong lech_{ten_moi}.csv")
    sys.exit(1)
print("KẾT LUẬN: khớp 100% ở mọi dòng và mọi ca biên đã thử.")
