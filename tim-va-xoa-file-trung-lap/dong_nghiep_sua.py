"""Giả lập: sau khi bạn xem trước, đồng nghiệp vẫn làm việc trên ổ chung.
Hai thay đổi xảy ra TRƯỚC khi bạn chạy --chuyen."""
import csv
import shutil
from pathlib import Path

from cau_hinh import BAO_CAO, THU_MUC_QUET

GOC = Path(THU_MUC_QUET)
with open(BAO_CAO, encoding="utf-8-sig") as fh:
    dong = list(csv.DictReader(fh))

# 1) Một file đang đánh dấu CHUYỂN bị mở ra, ghi chú thêm rồi lưu đè
sua = next(d for d in dong if d["Việc"] == "CHUYỂN"
           and d["File"].startswith("Email_dinh_kem/"))
with open(GOC / sua["File"], "ab") as fh:
    fh.write(b"\n% da doi chieu, ky nhay ngay 23/12/2026\n")
print(f"Đồng nghiệp sửa rồi lưu đè: {sua['File']}")

# 2) Bản GIỮ của một nhóm khác bị chuyển sang ổ khác
giu = next(d for d in dong if d["Việc"] == "GIỮ" and d["Nhóm"] != sua["Nhóm"]
           and d["File"].startswith("Hop_dong/"))
dich = Path("O_khac") / Path(giu["File"]).name
dich.parent.mkdir(exist_ok=True)
shutil.move(GOC / giu["File"], dich)
print(f"Đồng nghiệp chuyển sang ổ khác: {giu['File']}")
cung_nhom = [d["File"] for d in dong
             if d["Nhóm"] == giu["Nhóm"] and d["Việc"] == "CHUYỂN"]
print(f"  Bản sao của nhóm {giu['Nhóm']} vẫn còn trong ổ chung:")
for f in cung_nhom:
    print(f"    {f}")
