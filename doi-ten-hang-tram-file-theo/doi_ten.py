"""Đổi tên hàng loạt file trong một thư mục theo danh sách Excel.

Mặc định chỉ CHẠY THỬ: lập kế hoạch, ghi báo cáo, không đổi file nào.
Thêm --thuc-hien để đổi thật. Mỗi lần đổi thật có một file nhật ký để hoàn tác.
"""
import argparse
import csv
import difflib
import hashlib
import sys
from collections import Counter
from pathlib import Path

import openpyxl

from ten_file import khoa, tao_ten_moi
from xuat_bao_cao import ghi_bao_cao

ap = argparse.ArgumentParser()
ap.add_argument("--danh-sach", default="danh_sach_doi_ten.xlsx")
ap.add_argument("--thu-muc", default="ho_so_scan")
ap.add_argument("--thuc-hien", action="store_true")
a = ap.parse_args()
thu_muc = Path(a.thu_muc)
TY_LE_THIEU_TOI_DA = 0.10      # quá 10% dòng không thấy file gốc -> dừng hẳn

# 1) Đọc danh sách Excel, tìm cột theo tên (không phụ thuộc thứ tự cột)
ws = openpyxl.load_workbook(a.danh_sach, read_only=True).active
cac_dong = list(ws.iter_rows(values_only=True))
tieu_de = [khoa(o or "") for o in cac_dong[0]]
CAN = {"goc": "ten file goc", "ma": "ma nv", "ten": "ho ten",
       "loai": "loai giay to"}
thieu = [v for v in CAN.values() if v not in tieu_de]
if thieu:
    sys.exit(f"Danh sách thiếu cột: {thieu}. Cột đang có: {cac_dong[0]}")
cot = {k: tieu_de.index(v) for k, v in CAN.items()}

# 2) Lập kế hoạch cho từng dòng: chưa đổi gì cả
co_san = {p.name.casefold(): p for p in thu_muc.iterdir() if p.is_file()}
ke_hoach, sua_cach = [], 0
for so_dong, d in enumerate(cac_dong[1:], start=2):
    if not any(d):
        continue
    goc = str(d[cot["goc"]] or "")
    sua_cach += goc != goc.strip()
    goc = goc.strip()
    duoi = Path(goc).suffix
    moi, loi = tao_ten_moi(d[cot["ma"]], d[cot["ten"]], d[cot["loai"]], duoi)
    nguon = co_san.get(goc.casefold())
    if not loi and nguon is None:
        if moi.casefold() in co_san:
            loi = "Đã đổi từ trước"
        else:
            goi_y = difflib.get_close_matches(goc, [p.name for p in
                                                    co_san.values()], 1)
            loi = "Không thấy file gốc" + (f", gợi ý: {goi_y[0]}"
                                           if goi_y else "")
    ke_hoach.append({"dong": so_dong, "goc": goc, "moi": moi, "loi": loi,
                     "nguon": nguon})

# 3) Kiểm tra trùng: hai dòng cùng tên mới, hoặc tên mới đã có file khác
con_lai = [k for k in ke_hoach if not k["loi"]]
dem = Counter(k["moi"].casefold() for k in con_lai)
for k in con_lai:
    if dem[k["moi"].casefold()] > 1:
        k["loi"] = "Trùng tên mới với dòng khác"
    elif k["moi"].casefold() in co_san:
        k["loi"] = "Tên mới đã có file khác"

# 4) Tóm tắt kế hoạch
hop_le = [k for k in ke_hoach if not k["loi"]]
khong_thay = [k for k in ke_hoach if (k["loi"] or "").startswith("Không")]
co_trong_ds = {k["nguon"].name for k in ke_hoach if k["nguon"]}
co_trong_ds |= {k["moi"] for k in ke_hoach if k["moi"]}
ngoai_ds = sorted(p.name for p in co_san.values()
                  if p.name not in co_trong_ds)
print(f"Danh sách: {len(ke_hoach)} dòng · thư mục {thu_muc}: {len(co_san)} file")
print(f"Tự sửa khoảng trắng thừa ở tên file gốc: {sua_cach} dòng")
print(f"Sẽ đổi tên: {len(hop_le)} file")
ly_do = Counter(k["loi"].split(",")[0].split(":")[0]
                for k in ke_hoach if k["loi"])
for ten, so in ly_do.most_common():
    print(f"  Bỏ qua - {ten}: {so} dòng")
print(f"File trong thư mục nhưng không có trong danh sách: {len(ngoai_ds)}")
for k in khong_thay[:4]:
    print(f"  Dòng {k['dong']}: '{k['goc']}' -> {k['loi']}")
if len(khong_thay) > 4:
    print(f"  ... và {len(khong_thay) - 4} dòng khác không thấy file gốc")

if len(khong_thay) > TY_LE_THIEU_TOI_DA * len(ke_hoach):
    sys.exit(f"DỪNG: {len(khong_thay)}/{len(ke_hoach)} dòng không thấy file "
             "gốc.\nCó thể sai thư mục hoặc sai danh sách. Chưa đổi file nào.")

# 5) Đổi thật (chỉ khi có --thuc-hien), ghi nhật ký từng file ngay khi đổi
def ma_bam(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


da_doi = []
if a.thuc_hien and hop_le:
    Path("nhat_ky").mkdir(exist_ok=True)
    lan = len(list(Path("nhat_ky").glob("lan_*.csv"))) + 1
    nhat_ky = Path("nhat_ky") / f"lan_{lan:02d}.csv"
    with open(nhat_ky, "w", newline="", encoding="utf-8") as f:
        ghi = csv.writer(f)
        ghi.writerow(["thu_muc", "ten_cu", "ten_moi"])
        for k in hop_le:
            dich = thu_muc / k["moi"]
            if dich.exists():                    # chốt chặn cuối: không ghi đè
                k["loi"] = "Tên mới đã có file khác"
                continue
            truoc = ma_bam(k["nguon"])
            k["nguon"].rename(dich)
            ghi.writerow([thu_muc.resolve(), k["nguon"].name, k["moi"]])
            f.flush()
            da_doi.append((dich, truoc))
    khop = sum(ma_bam(dich) == truoc for dich, truoc in da_doi)
    print(f"ĐÃ ĐỔI TÊN: {len(da_doi)} file · nhật ký: {nhat_ky}")
    print(f"Kiểm tra nội dung (SHA-256): {khop}/{len(da_doi)} file giữ nguyên")
elif a.thuc_hien:
    print("Không có file nào cần đổi.")
else:
    print("CHẠY THỬ: chưa đổi file nào. Thêm --thuc-hien để đổi thật.")

trang_thai = "Đã đổi" if a.thuc_hien else "Sẽ đổi"
ghi_bao_cao("bao_cao_doi_ten.xlsx", ke_hoach, ngoai_ds, trang_thai)
print("Báo cáo: bao_cao_doi_ten.xlsx (sheet Kết quả, Ngoài danh sách)")
