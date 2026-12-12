"""Đọc nhật ký mà bao_cao_sang.py để lại sau 14 buổi sáng mô phỏng.

Dùng:  python xem_nhat_ky.py 03/12 12/12   (chỉ xem các buổi sáng đã chọn)
"""
import sys
from pathlib import Path

dong = Path("mo_phong/nhat_ky.txt").read_text(encoding="utf-8").splitlines()
chon = sys.argv[1:]
print(f"nhat_ky.txt: {len(dong)} dòng; xem buổi sáng {', '.join(chon)}")
for d in dong:
    if d[:5] in chon:
        print(d)
