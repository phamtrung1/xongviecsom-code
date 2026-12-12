"""Soi các ô ngày "lạ" trong file gốc, rồi thử hàm đọc ngày với ô khó."""
from datetime import date, datetime

import pandas as pd
from openpyxl import load_workbook

from doc_ngay import doc_ngay

# 1) Mở file gốc bằng openpyxl để thấy đúng kiểu dữ liệu của từng ô
ws = load_workbook("du_lieu/danh_sach_hop_dong.xlsx").active
cot = {o.value: o.column for o in ws[1]}
print("Ô ngày KHÔNG phải ô ngày thật trong file gốc:")
for dong in ws.iter_rows(min_row=2):
    for ten in ("Ngày bắt đầu", "Ngày kết thúc"):
        v = dong[cot[ten] - 1].value
        if v is None or isinstance(v, datetime):
            continue
        kieu = "ô chữ" if isinstance(v, str) else "ô số "
        print(f"  dòng {dong[0].row:>3} · {ten:<13} · {kieu} · {v!r}")


def in_ngay(d):
    return d.strftime("%d/%m/%Y") if d else "None (đưa vào Cần kiểm tra)"


# 2) Thử hàm đọc ngày với những ô khó, biết trước đáp án
print("Thử hàm đọc ngày:")
for o in [datetime(2026, 12, 15), "15/12/2026", " 05/01/2027 ", 46371,
          "2026-12-15", "31/02/2027", "12 tháng", None]:
    ten = "ô ngày thật 15/12/2026" if isinstance(o, datetime) else repr(o)
    print(f"  {ten:<24} -> {in_ngay(doc_ngay(o))}")

# 3) Vì sao không đưa thẳng cả cột cho pandas đoán?
print("Nếu để pandas tự đoán:")
print(f"  pd.to_datetime(46371)        -> {pd.to_datetime(46371)}")
print(f"  pd.to_datetime('05/01/2027') -> "
      f"{pd.to_datetime('05/01/2027'):%d/%m/%Y}  (thành ngày 1 tháng 5)")
print(f"  Đáp án đúng: 46371 là ngày {in_ngay(doc_ngay(46371))}, "
      f"'05/01/2027' là ngày {in_ngay(doc_ngay('05/01/2027'))}")
assert doc_ngay(46371) == date(2026, 12, 15)
