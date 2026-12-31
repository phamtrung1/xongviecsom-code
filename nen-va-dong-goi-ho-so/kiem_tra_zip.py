"""Mở lại từng file ZIP đã tạo, đọc thử mọi tệp bên trong và đối chiếu
mã SHA-256 với DANH_SACH_TEP.csv. Có lỗi thì thoát với mã 1."""
import csv
import hashlib
import io
import sys
import zipfile
from pathlib import Path

from cau_hinh import THU_MUC_RA


def kiem_tra(duong_zip):
    """Trả về (số tệp, danh sách lỗi) của một file ZIP."""
    try:
        with zipfile.ZipFile(duong_zip) as z:
            hong = z.testzip()                 # đọc thử, kiểm tra CRC từng tệp
            if hong:
                return 0, [f"tệp hỏng bên trong: {hong}"]
            ds = list(csv.DictReader(io.StringIO(
                z.read("DANH_SACH_TEP.csv").decode("utf-8"))))
            loi = []
            for d in ds:
                ten = f"{d['Thu muc']}/{d['Ten tep']}"
                if ten not in z.namelist():
                    loi.append(f"thiếu {ten}")
                elif hashlib.sha256(z.read(ten)).hexdigest() != d["SHA-256"]:
                    loi.append(f"sai nội dung {ten}")
            thua = len(z.namelist()) - 1 - len(ds)
            if thua:
                loi.append(f"có {thua} tệp không nằm trong danh sách")
            return len(ds), loi
    except (zipfile.BadZipFile, KeyError, OSError) as e:
        return 0, [f"không đọc được: {e}"]


cac_zip = sorted(Path(THU_MUC_RA).glob("*.zip"))
tong_tep, so_loi = 0, 0
for p in cac_zip:
    n, loi = kiem_tra(p)
    tong_tep += n
    if loi:
        so_loi += 1
        print(f"LỖI  {p.name}")
        for x in loi[:3]:
            print(f"     {x[:72]}")
print(f"Đã kiểm tra {len(cac_zip)} file ZIP, {tong_tep} tệp bên trong: "
      + ("tất cả khớp danh sách." if not so_loi else f"{so_loi} file lỗi."))
if so_loi:
    sys.exit("Dừng lại: đừng gửi file lỗi, hãy chạy lại dong_goi.py.")
