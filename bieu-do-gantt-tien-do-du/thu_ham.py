"""Thử từng hàm với những ô khó trước khi chạy trên cả bảng."""
from datetime import date

import pandas as pd

from lich import (LoiDuAn, chuan_ma, doc_ma_truoc, doc_phan_tram, doc_so_ngay,
                  ngay_lam_viec, xep_lich)

print("Mã việc:", [chuan_ma(o) for o in ["T 07", "t09", " T12 "]])
print("Làm sau:", doc_ma_truoc("T07, t05"), doc_ma_truoc("T05; T06"))
print("Số ngày:", [doc_so_ngay(o) for o in [5, 5.0, "8 ngày"]])
for loi_o in ["vài ngày", 0, 2.5]:
    try:
        doc_so_ngay(loi_o)
    except ValueError as e:
        print("  Báo lỗi:", e)
print("% xong:", [doc_phan_tram(o) for o in ["60%", "30 %", 45, None]])

# Ngày làm việc: việc 3 ngày bắt đầu thứ Năm 12/11/2026
bd = date(2026, 11, 12)
thuong = pd.Timestamp(bd) + pd.Timedelta(days=2)
dung = ngay_lam_viec(bd, 2)
THU = ["thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy",
       "Chủ nhật"]
print(f"3 ngày từ thứ Năm 12/11: cộng ngày lịch -> "
      f"{thuong:%d/%m} ({THU[thuong.weekday()]})")
print(f"  bỏ thứ Bảy, Chủ nhật       -> {dung:%d/%m} "
      f"({THU[dung.weekday()]})")


def mini(*viec):
    """Bảng nhỏ: (mã, số ngày, làm sau)."""
    return pd.DataFrame([{"ma": m, "so_ngay": n, "truoc": t,
                          "co_dinh": pd.NaT} for m, n, t in viec])


# Việc làm sau hai việc: bắt đầu sau việc KẾT THÚC MUỘN HƠN
lich = xep_lich(mini(("A", 2, []), ("B", 5, []), ("C", 1, ["A", "B"])))
c = lich.set_index("ma").loc["C"]
print(f"C làm sau A (2 ngày) và B (5 ngày): bắt đầu {c['bd']:%d/%m}")

# Vòng lặp: A chờ B, B chờ A
try:
    xep_lich(mini(("A", 2, ["B"]), ("B", 3, ["A"]), ("C", 1, [])))
except LoiDuAn as e:
    print("Vòng lặp ->", e)
