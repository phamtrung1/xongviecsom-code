"""Đối chiếu Downloads_mau sau khi hoàn tác với ảnh chụp lúc tạo dữ liệu:
còn đủ file không, nội dung có đổi không, ngày sửa đổi có giữ nguyên không."""
import csv
import hashlib
from collections import Counter
from pathlib import Path

GOC = Path("Downloads_mau")
with open("anh_chup_goc.csv", encoding="utf-8") as fh:
    anh_chup = list(csv.DictReader(fh))
hien_co = {p.name: p for p in GOC.iterdir() if p.is_file()}
ma = {ten: hashlib.sha256(p.read_bytes()).hexdigest()
      for ten, p in hien_co.items()}

ket_qua, dung_ngay, da_dung = Counter(), 0, set()
for d in anh_chup:
    p = Path(d["ten"])
    ung_vien = [d["ten"]] + [t for t in hien_co if t.startswith(
        f"{p.stem} (khôi phục") and t.endswith(p.suffix)]
    khop = [t for t in ung_vien if t in ma and t not in da_dung
            and ma[t] == d["sha256"]]
    # 2 file cùng nội dung: ưu tiên file có đúng ngày sửa đổi
    khop.sort(key=lambda t: int(hien_co[t].stat().st_mtime) != int(d["mtime"]))
    tim = khop[0] if khop else None
    if tim is None:
        ket_qua["thiếu hoặc sai nội dung"] += 1
        continue
    da_dung.add(tim)
    ket_qua["đúng tên" if tim == d["ten"] else "thêm chữ khôi phục"] += 1
    dung_ngay += int(hien_co[tim].stat().st_mtime) == int(d["mtime"])

n = len(anh_chup)
print(f"Đối chiếu {n} file trong ảnh chụp "
      f"({', '.join(f'{k} {v}' for k, v in Counter(x['dot'] for x in anh_chup).items())}):")
print(f"  Đúng tên, đúng nội dung:           {ket_qua['đúng tên']:>4}")
print(f"  Đúng nội dung, thêm chữ khôi phục: {ket_qua['thêm chữ khôi phục']:>4}")
print(f"  Thiếu hoặc sai nội dung:           "
      f"{ket_qua['thiếu hoặc sai nội dung']:>4}")
print(f"  Ngày sửa đổi giữ nguyên:      {dung_ngay:>4}/{n}")
print(f"File ngoài cùng hiện có: {len(hien_co)} · không rõ nguồn gốc: "
      f"{len(set(hien_co) - da_dung)}")
con = [p.name for p in (GOC / "Đã sắp xếp").rglob("*")]
print(f"Còn lại trong “Đã sắp xếp”: {', '.join(con) or 'không có gì'}")
