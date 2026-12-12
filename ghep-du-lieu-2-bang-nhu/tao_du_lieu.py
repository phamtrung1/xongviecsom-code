"""Tạo dữ liệu giả lập cho video: danh mục hàng hóa và sổ xuất kho tháng 11/2026
của một công ty văn phòng phẩm giả định. Seed cố định: chạy lại ra đúng như cũ.
Cố ý cài các lỗi hay làm VLOOKUP trả về #N/A."""
import random
from datetime import date
from pathlib import Path

from openpyxl import Workbook

rng = random.Random(1011)
Path("du_lieu").mkdir(exist_ok=True)

NHOM = {
    "01": ("Giấy", "Ram", ["Giấy A4 70gsm", "Giấy A4 80gsm", "Giấy A3 80gsm",
                           "Giấy in màu A4", "Giấy than", "Giấy note vàng",
                           "Giấy decal A4", "Giấy bìa màu A4", "Giấy fax",
                           "Giấy in nhiệt K80"]),
    "02": ("Bút", "Hộp", ["Bút bi xanh", "Bút bi đỏ", "Bút gel đen",
                          "Bút dạ quang", "Bút lông bảng", "Bút chì 2B",
                          "Bút xóa nước", "Bút ký mực nước", "Bút dạ kính",
                          "Ruột bút bi"]),
    "03": ("Lưu trữ", "Cái", ["Bìa còng 7cm", "Bìa còng 5cm", "Bìa lá A4",
                              "Kẹp tài liệu", "Hộp đựng hồ sơ", "Túi nút A4",
                              "Bìa nhựa 20 lá", "Kệ hồ sơ 3 tầng",
                              "Bìa trình ký", "Sổ danh thiếp"]),
    "04": ("Mực in", "Hộp", ["Mực laser 12A", "Mực laser 85A", "Mực laser 78A",
                             "Mực in phun đen", "Mực in phun màu",
                             "Mực máy photo", "Mực dấu xanh", "Mực dấu đỏ",
                             "Băng mực in kim", "Trống máy in"]),
}
GIA = {"01": (45_000, 120_000), "02": (25_000, 90_000),
       "03": (8_000, 350_000), "04": (60_000, 1_450_000)}

# ---- 1) Danh mục hàng hóa: 40 mã, mã có số 0 đứng đầu (lưu dạng chữ)
danh_muc = []
for ma_nhom, (nhom, dvt, ten_hang) in NHOM.items():
    for i, ten in enumerate(ten_hang, 1):
        lo, hi = GIA[ma_nhom]
        gia = rng.randrange(lo, hi, 1_000)
        danh_muc.append([f"{ma_nhom}{i:03d}", ten, nhom, dvt, gia,
                         date(2026, 1, 1)])
gia_moi = {}
cap_nhat = rng.sample(range(len(danh_muc)), 3)          # 3 mã bị tăng giá
for k in sorted(cap_nhat):
    ma, ten, nhom, dvt, gia, _ = danh_muc[k]
    moi = round(gia * 1.12, -3)
    gia_moi[ma] = moi
    # Người nhập không sửa dòng cũ mà dán thêm dòng mới ở cuối bảng
    danh_muc.append([ma, ten, nhom, dvt, moi, date(2026, 10, 1)])

wb = Workbook()
ws = wb.active
ws.title = "Danh mục"
ws.append(["Mã hàng", "Tên hàng", "Nhóm hàng", "ĐVT", "Đơn giá",
           "Ngày áp dụng"])
for d in danh_muc:
    ws.append(d)
for o in ws["F"][1:]:
    o.number_format = "DD/MM/YYYY"
wb.save("du_lieu/danh_muc_hang_hoa.xlsx")

# ---- 2) Sổ xuất kho tháng 11/2026 của 6 cửa hàng
CUA_HANG = ["CH Hoàn Kiếm", "CH Cầu Giấy", "CH Hải Châu", "CH Quận 1",
            "CH Thủ Đức", "CH Ninh Kiều"]
ma_dung = [d[0] for d in danh_muc[:40]]
dong = []
for so in range(1, 241):                                 # 240 phiếu xuất
    ngay = date(2026, 11, rng.randint(2, 28))
    ch = rng.choice(CUA_HANG)
    for ma in rng.sample(ma_dung, rng.randint(1, 5)):
        dong.append([f"PX{so:04d}", ngay, ch, ma, rng.randint(1, 30)])
dong.sort(key=lambda r: (r[1], r[0]))

# Cài lỗi trên cột Mã hàng
vi_tri = rng.sample(range(len(dong)), 60 + 25 + 9 + 3)
mat_so_0 = vi_tri[:60]          # gõ vào ô định dạng General: mất số 0 đầu
dau_cach = vi_tri[60:85]        # dán từ phần mềm khác: dấu cách thừa
ma_moi = vi_tri[85:94]          # hàng mới, chưa có trong danh mục
go_nham = vi_tri[94:]           # gõ chữ O thay cho số 0
for k in mat_so_0:
    dong[k][3] = int(dong[k][3])
for i, k in enumerate(dau_cach):
    dong[k][3] = dong[k][3] + " " if i % 3 else " " + dong[k][3]
for k in ma_moi:
    dong[k][3] = "03011"
for k in go_nham:
    dong[k][3] = "O" + dong[k][3][1:]

wb = Workbook()
ws = wb.active
ws.title = "Xuất kho"
ws.append(["Số phiếu", "Ngày xuất", "Cửa hàng", "Mã hàng", "Số lượng"])
for d in dong:
    ws.append(d)
for o in ws["B"][1:]:
    o.number_format = "DD/MM/YYYY"
wb.save("du_lieu/xuat_kho_T11_2026.xlsx")

dung_ma_tang_gia = sum(str(d[3]).strip().zfill(5) in gia_moi for d in dong)
print("Đã tạo 2 file trong thư mục du_lieu/ (dữ liệu giả lập, seed 1011):")
print(f"  danh_muc_hang_hoa.xlsx : {len(danh_muc)} dòng, 40 mã hàng, 4 nhóm")
print(f"    - {len(gia_moi)} mã tăng giá được dán thêm dòng mới ở cuối bảng:")
for ma, moi in gia_moi.items():
    cu = next(d[4] for d in danh_muc if d[0] == ma)
    print(f"      {ma}: {cu:,} -> {int(moi):,} đồng".replace(",", "."))
print(f"  xuat_kho_T11_2026.xlsx : {len(dong)} dòng, 240 phiếu, 6 cửa hàng")
print("Lỗi cài sẵn ở cột Mã hàng:")
print(f"  - {len(mat_so_0)} ô lưu dạng số, mất số 0 đầu (01003 -> 1003)")
print(f"  - {len(dau_cach)} ô có dấu cách thừa ở đầu hoặc cuối")
print(f"  - {len(ma_moi)} dòng mã 03011: hàng mới, chưa có trong danh mục")
print(f"  - {len(go_nham)} dòng gõ chữ O thay cho số 0")
print(f"  - {dung_ma_tang_gia} dòng dùng đúng mã của 3 mã tăng giá")
