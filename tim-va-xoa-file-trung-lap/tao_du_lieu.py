"""Tạo ổ chung GIẢ LẬP của phòng kế toán Công ty TNHH Minh An (tên giả).

Dữ liệu tạo ngẫu nhiên với seed cố định: chạy lại luôn ra y như cũ.
Nội dung mỗi file chỉ là byte ngẫu nhiên, có vài byte đầu giống loại file
thật (PDF, ảnh JPG, Excel), không phải tài liệu thật của ai.
"""
import csv
import hashlib
import os
import random
import shutil
from collections import Counter
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook

from cau_hinh import THU_MUC_QUET, UU_TIEN

rd = random.Random(2047)                          # seed cố định
GOC = Path(THU_MUC_QUET)
for cu in (GOC, Path("O_khac")):                  # xóa dữ liệu mẫu cũ
    if cu.exists():
        shutil.rmtree(cu)
DAU = {".pdf": b"%PDF-1.7\n", ".jpg": b"\xff\xd8\xff\xe0",
       ".xlsx": b"PK\x03\x04"}
MOC = datetime(2026, 9, 1, 8, 0).timestamp()      # 01/09/2026, 8 giờ sáng
tk = Counter()


def ghi(rel, du_lieu, ngay):
    """Ghi file, đặt ngày sửa = MOC + ngay (ngày) + vài giờ ngẫu nhiên."""
    p = GOC / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(du_lieu)
    t = MOC + ngay * 86400 + rd.randint(0, 9 * 3600)
    os.utime(p, (t, t))
    return p


def ngau_nhien(duoi, so_byte):
    return DAU[duoi] + rd.randbytes(so_byte - len(DAU[duoi]))


def sao(p, rel_moi, tre=1):
    """Bản sao y hệt nội dung, được lưu sau bản gốc vài ngày."""
    tk["ban_sao"] += 1
    tk["doi_ten"] += Path(rel_moi).name != p.name
    ngay = (p.stat().st_mtime - MOC) / 86400 + tre
    return ghi(rel_moi, p.read_bytes(), ngay)


def kb(a, b):
    return rd.randint(a * 1024, b * 1024)


# 1) Hợp đồng lao động: in từ cùng một mẫu nên 6.000 byte đầu giống hệt nhau
TEN = ["Nguyen Van An", "Tran Thi Binh", "Le Hoang Cuong", "Pham Thu Dung",
       "Hoang Minh Duc", "Vu Thi Hoa", "Dang Quoc Hung", "Bui Thanh Huong",
       "Do Van Khanh", "Ngo Thi Lan", "Duong Minh Long", "Ly Thi Mai",
       "Trinh Van Nam", "Mai Thi Oanh"]
MAU = rd.randbytes(6000)
co = [kb(150, 350) for _ in TEN]
for i in (0, 2, 4):                               # 3 cặp cùng dung lượng
    co[i + 1] = co[i]
    tk["cung_co"] += 1
hop_dong = [ghi(f"Hop_dong/HDLD_2026_{i:03d} - {ten}.pdf",
                DAU[".pdf"] + MAU + rd.randbytes(co[i - 1] - 6009),
                rd.randint(0, 20))
            for i, ten in enumerate(TEN, start=1)]

# 2) Hóa đơn: 16 hóa đơn mỗi tháng, tháng 9 đến tháng 11
co = [kb(30, 90) for _ in range(48)]
for a, b in [(1, 20), (5, 33), (9, 40), (14, 45)]:  # 4 cặp cùng dung lượng
    co[b] = co[a]
    tk["cung_co"] += 1
hoa_don, so = [], 1520
for i, n in enumerate(co):
    so += rd.randint(1, 9)
    thang = 9 + i // 16
    hoa_don.append(ghi(f"Hoa_don_2026/T{thang:02d}/HD_{so:07d}.pdf",
                       ngau_nhien(".pdf", n),
                       30 * (thang - 9) + rd.randint(0, 27)))

# 3) Báo cáo tháng (Excel)
for m in range(1, 11):
    ghi(f"Bao_cao_thang/Bao cao thang {m:02d}.xlsx",
        ngau_nhien(".xlsx", kb(60, 200)), 30 * (m - 8))

# 4) Ảnh chụp chứng từ chuyển khoản
anh = []
for i in range(36):
    ngay = rd.randint(0, 100)
    d = datetime.fromtimestamp(MOC + ngay * 86400)
    anh.append(ghi(f"Anh_chung_tu/CK_{d:%d%m}_{i + 1:02d}.jpg",
                   ngau_nhien(".jpg", kb(150, 700)), ngay))

# 5) Các bản sao y hệt nội dung, rải khắp nơi như ngoài đời
for p in rd.sample(anh, 18):                      # Zalo đổi tên ảnh
    sao(p, f"Zalo_nhan/z{rd.randint(10**9, 10**10 - 1)}"
           f"_{rd.randbytes(4).hex()}.jpg")
for p in rd.sample(hoa_don, 8):
    sao(p, f"Zalo_nhan/{p.stem} (1).pdf")
for p in rd.sample(hop_dong[6:], 6):
    sao(p, f"Email_dinh_kem/{p.name}")
for p in rd.sample(hoa_don, 6):
    sao(p, f"Email_dinh_kem/{p.name}")
for p in hoa_don[:16]:                            # sao lưu tay cả tháng 9
    sao(p, f"Desktop_cu/Sao luu T09/{p.name}")
for p in hop_dong[7:]:
    sao(p, f"Desktop_cu/Hop dong cu/{p.name}")
for p in rd.sample(hoa_don[16:32], 3):            # sao chép ngay tại chỗ
    sao(p, f"Hoa_don_2026/T10/{p.stem} - Copy.pdf")
for p in rd.sample(anh, 2):
    sao(p, f"Anh_chung_tu/{p.stem} (2).jpg")
for p, h in zip(rd.sample(anh, 2), rd.sample(hoa_don[32:], 2)):
    sao(p, f"Hoa_don_2026/T11/Chung tu {h.stem}.jpg")   # 2 nơi chính thức
    tk["hai_noi"] += 1

# 6) Cùng tên nhưng KHÁC nội dung: bản cũ nằm lại trong email, desktop
for rel in ["Email_dinh_kem/Bao cao thang 10.xlsx",
            "Desktop_cu/Bao cao thang 09.xlsx"]:
    ghi(rel, ngau_nhien(".xlsx", kb(60, 200)), 20)
    tk["cung_ten"] += 1


# 7) Bảng kê lưu 2 lần: cùng dữ liệu trong ô, nhưng người lưu khác nhau
def bang_ke(rel, nguoi_luu, ngay):
    r2 = random.Random(11)                        # dữ liệu ô giống hệt nhau
    wb = Workbook()
    ws = wb.active
    ws.title = "Bang ke"
    ws.append(["Số HĐ", "Ngày", "Khách hàng", "Thành tiền"])
    for i in range(40):
        ws.append([f"HD_{1600 + i:07d}", f"{r2.randint(1, 30):02d}/11/2026",
                   f"Khách {r2.randint(1, 25):02d}", r2.randint(5, 900) * 10_000])
    wb.properties.creator = "Phong ke toan"
    wb.properties.lastModifiedBy = nguoi_luu
    p = GOC / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    wb.save(p)
    t = MOC + ngay * 86400
    os.utime(p, (t, t))


bang_ke("Bao_cao_thang/Bang ke T11.xlsx", "Ngo Thi Lan", 85)
bang_ke("Email_dinh_kem/Bang ke T11.xlsx", "Trinh Van Nam", 86)

# 8) File rỗng, file ẩn, file khóa của Office: script phải bỏ qua
for rel in ["Desktop_cu/New Text Document.txt", "Zalo_nhan/ghi chu.txt",
            "Email_dinh_kem/New Text Document.txt", "Hop_dong/ghi chu.txt"]:
    ghi(rel, b"", 50)
    tk["rong"] += 1
ds_store = rd.randbytes(6148)
for rel in [".DS_Store", "Zalo_nhan/.DS_Store"]:
    ghi(rel, ds_store, 100)
ghi("Bao_cao_thang/~$Bao cao thang 10.xlsx", b"\x0bNgo Thi Lan".ljust(165),
    100)
tk["an_khoa"] = 3

# Ảnh chụp trạng thái ban đầu (đường dẫn + SHA-256) để đối chiếu cuối video
tat_ca = sorted(f for f in GOC.rglob("*") if f.is_file())
with open("anh_chup_ban_dau.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["file", "sha256"])
    for f in tat_ca:
        w.writerow([f.relative_to(GOC).as_posix(),
                    hashlib.sha256(f.read_bytes()).hexdigest()])

tong = sum(f.stat().st_size for f in tat_ca)
cap1 = sorted(p.name for p in GOC.iterdir() if p.is_dir())
print(f"Đã tạo ổ chung giả lập {GOC}/")
mb = f"{tong / 1024 / 1024:.1f}".replace(".", ",")
print(f"  {len(tat_ca)} file · {mb} MB · {len(cap1)} thư mục cấp 1")
print(f"  Chính thức: {', '.join(UU_TIEN)}")
print(f"  Tạm: {', '.join(x for x in cap1 if x not in UU_TIEN)}")
print("Cài sẵn để thử script:")
print(f"  - {tk['ban_sao']} bản sao y hệt nội dung, "
      f"{tk['doi_ten']} bản đã bị đổi tên")
print(f"  - {tk['cung_ten']} cặp cùng tên nhưng KHÁC nội dung (bản cũ)")
print(f"  - {tk['cung_co']} cặp cùng dung lượng nhưng khác nội dung")
print(f"  - {tk['hai_noi']} ảnh nằm ở 2 thư mục chính thức cùng lúc")
print("  - 1 bảng kê lưu 2 lần: cùng dữ liệu, khác người lưu")
print(f"  - {tk['rong']} file rỗng, {tk['an_khoa']} file ẩn hoặc file khóa")
