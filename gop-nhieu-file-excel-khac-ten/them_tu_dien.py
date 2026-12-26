"""Ghi lại các tên cột mới đã được NGƯỜI duyệt vào tu_dien_da_duyet.json.

Cách dùng:  python them_tu_dien.py "Emai=email" "Số tiền đã thu=bo_qua"
"""
import json
import sys
from pathlib import Path

from khop_cot import FILE_DA_DUYET, FILE_TU_DIEN, doc_tu_dien, khoa

cot_chuan = json.load(open(FILE_TU_DIEN, "rb")).keys()
tra = doc_tu_dien()
da_duyet = (json.load(open(FILE_DA_DUYET, "rb"))
            if Path(FILE_DA_DUYET).exists() else {})
for cap in sys.argv[1:]:
    ten, dich = cap.rsplit("=", 1)
    k = khoa(ten)
    if dich not in cot_chuan:
        sys.exit(f"Không có cột chuẩn '{dich}'")
    if tra.get(k, dich) != dich:
        sys.exit(f"'{ten}' đã thuộc {tra[k]}, không thêm vào {dich}")
    if k not in da_duyet.setdefault(dich, []):
        da_duyet[dich].append(k)
    tra[k] = dich
    print(f"  {ten!r:<18} -> {dich:<10} (lưu dạng '{k}')")

with open(FILE_DA_DUYET, "w", encoding="utf-8") as f:
    json.dump(da_duyet, f, ensure_ascii=False, indent=1)
print(f"Đã ghi {FILE_DA_DUYET}. Từ điển giờ có {len(tra)} cách viết")
