"""Hoàn tác: đưa mọi file về chỗ cũ theo nhật ký, lần chạy sau trước.
Kiểm tra hết rồi mới chuyển; có xung đột tên thì DỪNG, không ghi đè.
Cách chạy:  python hoan_tac.py [thư mục] [--giu-ca-hai]"""
import csv
import shutil
import sys
from pathlib import Path

from cau_hinh import NHAT_KY, THU_MUC_DICH

tham_so = [a for a in sys.argv[1:] if not a.startswith("--")]
thu_muc = Path(tham_so[0] if tham_so else "Downloads_mau").expanduser()
giu_ca_hai = "--giu-ca-hai" in sys.argv
nk = thu_muc / THU_MUC_DICH / NHAT_KY
if not nk.exists():
    sys.exit(f"Không có nhật ký {nk}: không có gì để hoàn tác.")
with open(nk, encoding="utf-8") as fh:
    dong = list(csv.DictReader(fh))

# Bước 1: kiểm tra trước, chưa chuyển gì
viec, mat, xung_dot, se_chiem = [], [], [], set()
for d in reversed(dong):  # lần chạy sau hoàn tác trước
    den, ve = thu_muc / d["den"], thu_muc / d["tu"]
    if not den.exists():
        mat.append(d["den"])
        continue
    if ve.exists() or ve in se_chiem:
        xung_dot.append((d["tu"], "đang có file khác" if ve.exists()
                         else "file khác cũng cần về đúng chỗ này"))
    se_chiem.add(ve)
    viec.append((den, ve))
print(f"Nhật ký: {len(dong)} lần chuyển, "
      f"{len({d['lan'] for d in dong})} lần chạy")
print(f"Còn đúng chỗ: {len(viec)} · không tìm thấy: {len(mat)} · "
      f"xung đột tên: {len(xung_dot)}")
for tu, ly_do in xung_dot:
    print(f"  {tu}: {ly_do}")
if xung_dot and not giu_ca_hai:
    print("DỪNG: chưa chuyển file nào, không ghi đè file nào.")
    print("Cách xử lý: đổi tên file mới, hoặc chạy lại với --giu-ca-hai")
    print("  (file trả về sẽ thêm chữ “khôi phục” vào cuối tên).")
    sys.exit(1)

# Bước 2: chuyển về; chỗ cũ đã có file thì giữ cả hai
doi_ten = 0
for den, ve in viec:
    goc, n = ve, 1
    while ve.exists():
        ve = goc.with_name(f"{goc.stem} (khôi phục{'' if n == 1 else f' {n}'})"
                           f"{goc.suffix}")
        n += 1
    doi_ten += ve != goc
    shutil.move(den, ve)
nk.rename(nk.with_name("nhat_ky_da_hoan_tac.csv"))  # tránh hoàn tác 2 lần
xoa = 0
for p in sorted((thu_muc / THU_MUC_DICH).rglob("*"), reverse=True):
    if p.is_dir() and not any(p.iterdir()):  # chỉ xóa thư mục RỖNG
        p.rmdir()
        xoa += 1
print(f"Đã trả về {len(viec)} file, {doi_ten} file thêm chữ “khôi phục”")
print(f"Đã xóa {xoa} thư mục rỗng do script tạo ra")
