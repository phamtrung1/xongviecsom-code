"""Đối chiếu ổ chung hiện tại với ảnh chụp lúc tạo dữ liệu:
có file nào mất, file nào khác nội dung không?"""
import csv
from pathlib import Path

from cau_hinh import THU_MUC_QUET, THUNG_CHO_XOA
from tim_trung import ma_bam

goc = Path(THU_MUC_QUET)
with open("anh_chup_ban_dau.csv", encoding="utf-8") as fh:
    ban_dau = {d["file"]: d["sha256"] for d in csv.DictReader(fh)}
hien_tai = {f.relative_to(goc).as_posix(): f for f in goc.rglob("*")
            if f.is_file() and f.relative_to(goc).parts[0] != THUNG_CHO_XOA}

y_het = [k for k, h in ban_dau.items() if k in hien_tai
         and ma_bam(hien_tai[k]) == h]
khac = [k for k in ban_dau if k in hien_tai and k not in y_het]
mat = [k for k in ban_dau if k not in hien_tai]
moi = [k for k in hien_tai if k not in ban_dau]
print(f"Đối chiếu với ảnh chụp ban đầu ({len(ban_dau)} file):")
print(f"  Y hệt ban đầu: {len(y_het)} file")
for nhan, ds in [("Khác nội dung", khac), ("Không còn trong ổ", mat),
                 ("File mới", moi)]:
    print(f"  {nhan}: {len(ds)} file")
    for k in ds:
        print(f"    {k}")
