"""Trả file trong thùng chờ xóa về đúng chỗ cũ, theo nhật ký.
  python khoi_phuc.py        -> khôi phục lần chuyển gần nhất
  python khoi_phuc.py 2      -> khôi phục lần chuyển thứ 2"""
import csv
import shutil
import sys
from pathlib import Path

from cau_hinh import NHAT_KY, THU_MUC_QUET, THUNG_CHO_XOA
from tim_trung import ma_bam

goc = Path(THU_MUC_QUET)
nk = goc / THUNG_CHO_XOA / NHAT_KY
if not nk.exists():
    sys.exit("Không có nhật ký: chưa chuyển file nào.")
with open(nk, encoding="utf-8") as fh:
    dong = list(csv.DictReader(fh))
lan = sys.argv[1] if len(sys.argv) > 1 else max((d["lan"] for d in dong),
                                                key=int, default="")
can_tra = [d for d in dong if d["lan"] == lan]
if not can_tra:
    sys.exit(f"Nhật ký không có lần chuyển {lan!r}.")

da_tra, loi = [], []
for d in can_tra:
    tu, ve = goc / d["den"], goc / d["tu"]
    if not tu.exists():
        loi.append((d["tu"], "không thấy trong thùng"))
    elif ve.exists():
        loi.append((d["tu"], "chỗ cũ đã có file khác, không ghi đè"))
    else:
        ve.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(tu, ve)
        da_tra.append(d)
khop = sum(ma_bam(goc / d["tu"]) == d["sha256"] for d in da_tra)

# Ghi lại nhật ký: bỏ các dòng đã trả về; dọn thư mục rỗng trong thùng
con_lai = [d for d in dong if d not in da_tra]
with open(nk, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["lan", "tu", "den", "giu_lai", "sha256"])
    w.writeheader()
    w.writerows(con_lai)
thung = goc / THUNG_CHO_XOA / f"lan_{lan}"
for p in sorted(thung.rglob("*"), reverse=True) + [thung]:
    if p.is_dir() and not any(p.iterdir()):
        p.rmdir()

print(f"Khôi phục lần {lan}: trả về {len(da_tra)}/{len(can_tra)} file")
print(f"  Kiểm tra SHA-256 sau khi trả: {khop}/{len(da_tra)} file khớp nhật ký")
for ten, ly_do in loi:
    print(f"  KHÔNG trả: {ten} -> {ly_do}")
print(f"  Thư mục {thung.relative_to(goc)}/ "
      f"{'vẫn còn' if thung.exists() else 'đã được dọn'}")
