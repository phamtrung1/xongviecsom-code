"""Giả lập một tuần sau: tải thêm 6 file mới vào Downloads_mau (seed cố định)."""
import csv
import hashlib
import os
import random
from datetime import datetime
from pathlib import Path

random.seed(2027)
GOC = Path("Downloads_mau")
cu = {d["ten"]: d["sha256"] for d in csv.DictReader(
    open("anh_chup_goc.csv", encoding="utf-8"))}
tim_cu = next(p for p in GOC.rglob("Thong_bao_nghi_Tet_2027.pdf"))

MOI = [  # tên, ngày giờ, nội dung (None = nội dung mới)
    ("Danh_sach_qua_Tet_nhan_vien.xlsx", datetime(2026, 12, 21, 9, 5), None),
    ("Lich_truc_Tet_2027.docx", datetime(2026, 12, 21, 10, 30), None),
    ("IMG_20261221_1615.jpg", datetime(2026, 12, 21, 16, 15), None),
    # cùng tên với file tháng 12 đã sắp xếp, nhưng là bản khác
    ("Bang_ke_chi_phi_T12.xlsx", datetime(2026, 12, 22, 8, 50), None),
    # tải lại đúng file cũ (cùng tên, cùng nội dung)
    ("Thong_bao_nghi_Tet_2027.pdf", datetime(2026, 12, 22, 11, 0),
     tim_cu.read_bytes()),
    ("Video_tat_nien.mp4.crdownload", datetime(2026, 12, 22, 17, 0), None),
]
with open("anh_chup_goc.csv", "a", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    for ten, t, nd in MOI:
        nd = nd or random.randbytes(random.randint(300, 6000))
        (GOC / ten).write_bytes(nd)
        os.utime(GOC / ten, (t.timestamp(), t.timestamp()))
        w.writerow([ten, hashlib.sha256(nd).hexdigest(), int(t.timestamp()),
                    "tuần sau"])
        trung = "  (đã có, cùng nội dung)" if hashlib.sha256(
            nd).hexdigest() in cu.values() else ""
        print(f"Tải về {t:%d/%m %H:%M}  {ten}{trung}")
print(f"Ngoài cùng hiện có {sum(p.is_file() for p in GOC.iterdir())} file")
