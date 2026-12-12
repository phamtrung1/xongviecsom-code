"""Tạo thư mục du_lieu với các file hóa đơn XML giả lập (seed cố định).

Mỗi file là một hóa đơn đầu vào của "Công ty TNHH Xưởng Mẫu Việt", kỳ 10/2026.
Mã số thuế, tên công ty và số tiền đều là dữ liệu giả lập.
"""
import random
import shutil
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path

from hoa_don import MST_CONG_TY, so_vn, tinh_thue

rng = random.Random(2026)
THU_MUC = Path("du_lieu")
shutil.rmtree(THU_MUC, ignore_errors=True)
THU_MUC.mkdir()

NHA_CUNG_CAP = [
    # tên, MST, ký hiệu, các thuế suất hay gặp, các mặt hàng
    ("Công ty TNHH Giấy Bình Minh", "0999100011", "1C26TBM", [10],
     ["Giấy A4 Double A", "Giấy in màu", "Bìa hồ sơ", "Sổ ghi chép"]),
    ("Công ty CP Điện Máy Phương Nam", "0999100022", "1C26TPN", [8, 10],
     ["Máy in laser", "Màn hình 24 inch", "Chuột không dây", "Bàn phím"]),
    ("Công ty TNHH Vận Tải Sông Hồng", "0999100033-001", "1C26TSH", [8],
     ["Cước vận chuyển nội tỉnh", "Cước vận chuyển liên tỉnh"]),
    ("Công ty TNHH Thực Phẩm Xanh Việt", "0999100044", "1C26TXV", [5, 8],
     ["Nước uống đóng bình", "Cà phê hòa tan", "Trà túi lọc"]),
    ("Công ty CP Viễn Thông Hải Vân", "0999100055", "1C26THV", [10],
     ["Cước internet cáp quang", "Cước điện thoại cố định"]),
    ("Công ty TNHH Dịch Vụ Vệ Sinh An Phát", "0999100066", "1C26TAP", [8, 10],
     ["Dịch vụ vệ sinh văn phòng", "Hóa chất lau sàn"]),
]


def tao_hoa_don(stt, ncc, ngay):
    ten, mst, ky_hieu, thue_suat, hang = ncc
    dong = []
    for _ in range(rng.randint(1, 4)):
        ts = rng.choice(thue_suat)
        tien = rng.randint(40, 4800) * 1000 + rng.choice([0, 0, 500])
        dong.append([rng.choice(hang), tien, ts, tinh_thue(tien, ts)])
    return {"ncc": ncc, "so": f"{stt:08d}", "ngay": ngay, "dong": dong,
            "mst_mua": MST_CONG_TY, "ten_ban": ten, "mst_ban": mst}


def them(cha, ten, chu=None):
    nut = ET.SubElement(cha, ten)
    if chu is not None:
        nut.text = str(chu)
    return nut


def ghi_xml(hd, ten_file, kieu_tien=str):
    """Ghi 1 hóa đơn ra file XML; kieu_tien quyết định cách viết số tiền."""
    goc = ET.Element("HoaDon")
    tq = them(goc, "TongQuan")
    them(tq, "KyHieu", hd["ncc"][2])
    them(tq, "SoHD", hd["so"])
    them(tq, "NgayLap", hd["ngay"].isoformat())
    ban = them(goc, "NguoiBan")
    them(ban, "Ten", hd["ten_ban"])
    them(ban, "MST", hd["mst_ban"])
    mua = them(goc, "NguoiMua")
    them(mua, "Ten", "Công ty TNHH Xưởng Mẫu Việt")
    them(mua, "MST", hd["mst_mua"])
    for ten, tien, ts, thue in hd["dong"]:
        d = them(goc, "DongHang")
        them(d, "Ten", ten)
        them(d, "ThanhTien", kieu_tien(tien))
        them(d, "ThueSuat", ts)
        them(d, "TienThue", kieu_tien(thue))
    chua = sum(d[1] for d in hd["dong"])
    thue = hd.get("thue_tong", sum(d[3] for d in hd["dong"]))
    tc = them(goc, "TongCong")
    them(tc, "TienChuaThue", kieu_tien(chua))
    them(tc, "TienThue", kieu_tien(thue))
    them(tc, "TongThanhToan", kieu_tien(hd.get("tong", chua + thue)))
    ET.indent(goc)
    (THU_MUC / ten_file).write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        + ET.tostring(goc, encoding="unicode"), encoding="utf-8")


# ---- 1) 50 hóa đơn, phần lớn lập trong tháng 10/2026
cac_hd = []
so_cuoi = {n[1]: rng.randint(100, 900) for n in NHA_CUNG_CAP}
for i in range(50):
    ncc = NHA_CUNG_CAP[i % len(NHA_CUNG_CAP)] if i < 12 else rng.choice(NHA_CUNG_CAP)
    so_cuoi[ncc[1]] += rng.randint(1, 6)
    ngay = date(2026, 10, 1) + timedelta(days=rng.randint(0, 30))
    cac_hd.append(tao_hoa_don(so_cuoi[ncc[1]], ncc, ngay))

# ---- 2) cài sẵn các lỗi hay gặp vào những hóa đơn cố định
vi_tri = rng.sample(range(50), 8)
for k in vi_tri[:2]:                       # tổng thanh toán cộng sai
    chua = sum(d[1] for d in cac_hd[k]["dong"])
    thue = sum(d[3] for d in cac_hd[k]["dong"])
    cac_hd[k]["tong"] = chua + thue + 100000
for k in vi_tri[2:3]:                      # tiền thuế tính theo 8% dù ghi 10%
    d = cac_hd[k]["dong"][0]
    d[2], d[3] = 10, tinh_thue(d[1], 8)
    cac_hd[k]["thue_tong"] = sum(x[3] for x in cac_hd[k]["dong"])
for k in vi_tri[3:4]:                      # MST người mua gõ sai
    cac_hd[k]["mst_mua"] = "0999000010"
for k in vi_tri[4:5]:                      # MST người bán mất số 0 đầu
    cac_hd[k]["mst_ban"] = cac_hd[k]["mst_ban"].lstrip("0")
for k in vi_tri[5:8]:                      # hóa đơn của tháng trước
    cac_hd[k]["ngay"] = date(2026, 9, rng.randint(24, 30))

# ---- 3) ghi file; một số file ghi số tiền có ".00", tên file mỗi nơi một kiểu
ten_file = []
for k, hd in enumerate(cac_hd):
    kieu = (lambda x: f"{x}.00") if k % 5 == 0 else str
    if k % 3 == 0:
        ten = f"hoadon_{hd['ncc'][2]}_{hd['so']}.xml"
    elif k % 3 == 1:
        ten = f"{hd['ncc'][2]}-{hd['so']}.xml"
    else:
        ten = f"Hoa don {hd['so']} {hd['ncc'][1][-4:]}.xml"
    ghi_xml(hd, ten, kieu)
    ten_file.append(ten)

# ---- 4) 6 file tải về hai lần (thêm " (1)"), 1 file trong đó có số tiền khác
so_trung_y_het = 0
for k in rng.sample(range(50), 6):
    ten_moi = ten_file[k].replace(".xml", " (1).xml")
    hd = cac_hd[k]
    if so_trung_y_het == 5:                # bản thứ 6: nhập lại, tiền khác
        hd = dict(hd, dong=[list(d) for d in hd["dong"]])
        hd["dong"][0][1] += 10000
        hd["dong"][0][3] = tinh_thue(hd["dong"][0][1], hd["dong"][0][2])
        hd.pop("thue_tong", None)
        hd.pop("tong", None)
    ghi_xml(hd, ten_moi)
    so_trung_y_het += 1

n_file = len(list(THU_MUC.glob("*.xml")))
n_dong = sum(len(h["dong"]) for h in cac_hd)
n_ngoai_ky = sum(1 for h in cac_hd if h["ngay"].month != 10)
n_dau_cham = sum(1 for k in range(50) if k % 5 == 0)
print(f"Tạo {n_file} file XML trong thư mục du_lieu")
print(f"  {len(cac_hd)} hóa đơn thật, {so_vn(n_dong)} dòng hàng, "
      f"{len(NHA_CUNG_CAP)} nhà cung cấp")
print(f"  {n_file - len(cac_hd)} file là bản tải trùng (tên thêm ' (1)')")
print(f"  {n_dau_cham} file ghi số tiền kiểu '1250000.00'")
print(f"  {n_ngoai_ky} hóa đơn lập ngoài tháng 10/2026")
print("  2 hóa đơn cộng sai tổng, 1 sai thuế, 1 sai MST mua, 1 sai MST bán")
print("  1 file tải trùng nhưng số tiền khác bản gốc")
