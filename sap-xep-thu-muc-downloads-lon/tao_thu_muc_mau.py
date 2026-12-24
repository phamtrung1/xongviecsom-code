"""Tạo thư mục Downloads_mau lộn xộn (dữ liệu giả, seed cố định).
Nội dung mỗi file chỉ là vài nghìn byte ngẫu nhiên: đủ để so trùng nội dung,
không mở được bằng Excel hay Word. Ngày sửa đổi được đặt sẵn từ 08 đến 12/2026."""
import csv
import hashlib
import os
import random
import shutil
from datetime import datetime, timedelta
from pathlib import Path

random.seed(2026)
GOC = Path("Downloads_mau")
if GOC.exists():
    shutil.rmtree(GOC)
GOC.mkdir()

CN = ["HN", "HCM", "DN", "CT"]
CTY = ["Minh_Phat", "An_Khang", "Hoa_Binh", "Tan_Tien", "Sao_Viet"]
MAU = {  # mẫu tên file hay gặp ở dân văn phòng; {m}=tháng, {n}=số, ...
    "pdf": ["Hoa_don_GTGT_{so}.pdf", "Sao_ke_tai_khoan_T{m}.pdf",
            "Bien_ban_ban_giao_{n}.pdf", "Hop_dong_mua_ban_{cty}.pdf",
            "SCAN_{so4}.PDF", "Bao_gia_{cty}.pdf"],
    "excel": ["Bao_cao_doanh_thu_{cn}_T{m}.xlsx", "Ton_kho_{cn}_{ddmm}.xlsx",
              "Danh_sach_khach_hang_{cn}.xlsx", "export_don_hang_{ymd}.csv",
              "Bang_luong_T{m}_ban_{n}.xlsx", "Doi_soat_COD_{ddmm}.xls"],
    "word": ["Cong_van_so_{n}.docx", "Quyet_dinh_{n}.docx",
             "Bien_ban_hop_{ddmm}.docx", "To_trinh_{n}.doc"],
    "ppt": ["Slide_hop_giao_ban_T{m}.pptx", "Dao_tao_nhan_vien_moi_{n}.pptx"],
    "anh": ["IMG_{ymd}_{hhmm}.jpg", "IMG_{ymd}_{hhmm}.JPG",
            "Screenshot_{ymd}_{hhmm}.png", "anh_chuyen_khoan_{n}.png"],
    "media": ["Ghi_am_cuoc_hop_{ddmm}.m4a", "Huong_dan_phan_mem_{n}.mp4"],
    "nen": ["Ho_so_thau_{n}.zip", "Chung_tu_T{m}.zip", "Hinh_su_kien_{n}.rar"],
    "cai": ["Driver_may_in_v{n}.exe", "Phan_mem_ke_toan_setup_{n}.msi"],
    "khac": ["ghi_chu_{n}.txt", "lich_hop_{ddmm}.ics", "du_lieu_may_cc_{n}.dat",
             "chung_thu_so_{n}.cer"],
}
TRONG_SO = {"pdf": 30, "excel": 34, "word": 18, "ppt": 5, "anh": 30,
            "media": 4, "nen": 9, "cai": 5, "khac": 8}
BAT_DAU = datetime(2026, 8, 3, 8, 0)


def ngay_ngau_nhien():
    return BAT_DAU + timedelta(days=random.randint(0, 139),
                               minutes=random.randint(0, 600))


def dat_ten(mau, t):
    return mau.format(m=t.month, n=random.randint(1, 99), so=random.randint(
        1000, 9999), so4=random.randint(1, 9999), cty=random.choice(CTY),
        cn=random.choice(CN), ddmm=t.strftime("%d%m"), ymd=t.strftime(
        "%Y%m%d"), hhmm=t.strftime("%H%M"))


def tao(ten, t, noi_dung=None):
    p = GOC / ten
    noi_dung = noi_dung or random.randbytes(random.randint(300, 6000))
    p.write_bytes(noi_dung)
    os.utime(p, (t.timestamp(), t.timestamp()))
    return noi_dung


# 1) File cố định dùng lại ở các bước sau (tên có dấu, không đuôi...)
CO_DINH = [("Bang_ke_chi_phi_T12.xlsx", datetime(2026, 12, 5, 9, 12)),
           ("Thong_bao_nghi_Tet_2027.pdf", datetime(2026, 12, 9, 14, 3)),
           ("Hop_dong_thue_van_phong_2027.pdf", datetime(2026, 12, 11, 10, 40)),
           ("Báo giá máy lạnh phòng họp.pdf", datetime(2026, 9, 17, 15, 20)),
           ("Danh sách đăng ký du lịch hè.xlsx", datetime(2026, 8, 12, 11, 5)),
           ("Mẫu đơn xin nghỉ phép.docx", datetime(2026, 10, 2, 8, 30)),
           ("README", datetime(2026, 8, 20, 16, 45)),
           ("ma_kich_hoat", datetime(2026, 11, 3, 9, 0))]
noi_dung = {}
for ten, t in CO_DINH:
    noi_dung[ten] = (tao(ten, t), t)

# 2) 142 file sinh ngẫu nhiên theo mẫu
nhom = list(TRONG_SO)
while len(noi_dung) < 150:
    t = ngay_ngau_nhien()
    ten = dat_ten(random.choice(MAU[random.choices(
        nhom, weights=TRONG_SO.values())[0]]), t)
    if ten not in noi_dung:
        noi_dung[ten] = (tao(ten, t), t)

# 3) File trùng: tải lại cùng một file -> "(1)", hoặc lưu ảnh Zalo 2 lần
ngau_nhien = sorted(set(noi_dung) - {ten for ten, _ in CO_DINH})
anh = [x for x in ngau_nhien if x.startswith("IMG_")]
goc_trung = random.sample(anh, 3)
goc_trung = random.sample([x for x in ngau_nhien if x not in goc_trung],
                          11) + goc_trung
for i, ten in enumerate(goc_trung):
    nd, t = noi_dung[ten]
    p = Path(ten)
    moi = (f"{p.stem} (1){p.suffix}" if i < 11
           else f"z_anh_zalo_{random.randint(100000, 999999)}.jpg")
    t2 = t + timedelta(days=random.randint(0, 6), minutes=random.randint(5, 300))
    noi_dung[moi] = (tao(moi, t2, nd), t2)

# 4) File phải bỏ qua: đang tải dở, file ẩn, file khóa, file hệ thống
BO_QUA = ["Bao_cao_thue_Q4.pdf.crdownload", "video_tat_nien.mp4.part",
          ".DS_Store", "~$Bang_ke_chi_phi_T12.xlsx", "desktop.ini"]
for ten in BO_QUA:
    t = datetime(2026, 12, 20, 17, 30)
    noi_dung[ten] = (tao(ten, t), t)

# 5) Hai thư mục con (giải nén ra), script sẽ giữ nguyên
for tm, so in [("Hinh_su_kien_tat_nien", 3), ("Ho_so_thau_07", 2)]:
    (GOC / tm).mkdir()
    for k in range(so):
        (GOC / tm / f"tep_{k + 1}.dat").write_bytes(random.randbytes(500))

# Ảnh chụp ban đầu: tên, mã nội dung, ngày sửa đổi (để đối chiếu sau hoàn tác)
with open("anh_chup_goc.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ten", "sha256", "mtime", "dot"])
    for ten, (nd, t) in sorted(noi_dung.items()):
        w.writerow([ten, hashlib.sha256(nd).hexdigest(), int(t.timestamp()),
                    "ban đầu"])

ds = [p for p in GOC.iterdir() if p.is_file()]
hoa = sum(p.suffix != p.suffix.lower() for p in ds)
co_dau = sum(not p.name.isascii() for p in ds)
khong_duoi = sum(p.suffix == "" and not p.name.startswith(".") for p in ds)
ngay = sorted(datetime.fromtimestamp(p.stat().st_mtime) for p in ds)
print(f"Đã tạo {GOC}/ (seed 2026, dữ liệu giả):")
print(f"  {len(ds)} file nằm ngoài cùng, 2 thư mục con")
print(f"  Ngày sửa đổi: {ngay[0]:%d/%m/%Y} đến {ngay[-1]:%d/%m/%Y}")
print("Lỗi cài sẵn:")
print(f"  14 file trùng nội dung (11 file đuôi (1), 3 ảnh Zalo lưu lại)")
print(f"  2 file đang tải dở, 2 file ẩn hoặc khóa, 1 file hệ thống")
print(f"  {hoa} file đuôi viết hoa, {co_dau} tên có dấu, {khong_duoi} không đuôi")
