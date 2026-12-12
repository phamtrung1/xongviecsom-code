"""Hoàn tác lần đổi tên gần nhất, dựa vào file nhật ký.

Đi ngược từ dòng cuối lên, chỉ đổi lại khi tên mới còn và tên cũ còn trống.
"""
import csv
import sys
from pathlib import Path

cac_lan = sorted(Path("nhat_ky").glob("lan_*.csv"))
if not cac_lan:
    sys.exit("Chưa có nhật ký nào, không có gì để hoàn tác.")
nhat_ky = Path(sys.argv[1]) if len(sys.argv) > 1 else cac_lan[-1]
dong = list(csv.DictReader(open(nhat_ky, encoding="utf-8")))
if not dong:
    sys.exit(f"{nhat_ky} trống, không có gì để hoàn tác.")
print(f"Hoàn tác theo {nhat_ky}: {len(dong)} file")

tra_lai, bo_qua = 0, []
for d in reversed(dong):
    moi = Path(d["thu_muc"]) / d["ten_moi"]
    cu = Path(d["thu_muc"]) / d["ten_cu"]
    if moi.exists() and not cu.exists():
        moi.rename(cu)
        tra_lai += 1
    else:
        bo_qua.append(d["ten_moi"])
print(f"Đã trả lại tên cũ: {tra_lai}/{len(dong)} file")
for ten in bo_qua[:5]:
    print(f"  Không hoàn tác được: {ten}")
nhat_ky.rename(nhat_ky.with_suffix(".da_hoan_tac"))
thu_muc = Path(dong[0]["thu_muc"])
ten_goc = [p for p in thu_muc.iterdir() if p.name.startswith(("Scan_", "IMG_"))]
print(f"Thư mục {thu_muc.name} hiện có {len(list(thu_muc.iterdir()))} file,"
      f" {len(ten_goc)} file mang tên máy scan, điện thoại")
