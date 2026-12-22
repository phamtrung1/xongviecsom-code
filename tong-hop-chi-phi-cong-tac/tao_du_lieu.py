"""Tạo thư mục phiếu đề nghị thanh toán công tác phí GIẢ LẬP: 36 phiếu,
24 nhân viên, kỳ 11/2026. Dữ liệu tổng hợp (tên người là tên giả), seed cố
định 83. Cố tình cài sẵn những lỗi hay gặp khi nhiều người tự điền phiếu."""
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

import quy_dinh as qd

rd = random.Random(83)
PHONG = ["Kinh doanh", "Kỹ thuật", "Kế toán", "Marketing", "Mua hàng",
         "Hành chính"]
TEN = ["Nguyễn Hoàng Anh", "Trần Minh Châu", "Lê Quốc Bảo", "Phạm Thu Hằng",
       "Hoàng Gia Huy", "Vũ Ngọc Lan", "Đặng Thanh Tùng", "Bùi Khánh Linh",
       "Đỗ Đức Mạnh", "Ngô Phương Thảo", "Dương Hải Đăng", "Lý Mỹ Duyên",
       "Hồ Trọng Nghĩa", "Trịnh Bảo Ngọc", "Phan Anh Tuấn", "Mai Diễm My",
       "Tạ Quang Vinh", "Lương Hồng Nhung", "Đinh Công Sơn", "Cao Thùy Dương",
       "Võ Thành Long", "Châu Kim Ngân", "Kiều Đình Phong", "La Bích Hạnh"]
NV = [(f"NV{101 + i}", ten, PHONG[i % 6]) for i, ten in enumerate(TEN)]
XA = {"Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Cần Thơ", "Nha Trang"}
NOI_DEN = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Cần Thơ", "Nha Trang",
           "Hải Phòng", "Huế", "Vinh", "Buôn Ma Thuột"]
MUC_DICH = ["Gặp khách hàng", "Khảo sát mặt bằng", "Tập huấn", "Giao hàng",
            "Kiểm tra kho", "Dự hội chợ"]
da_dung_ct = set()


def so_ct():
    while True:
        ct = f"HD{rd.randrange(100000, 999999)}"
        if ct not in da_dung_ct:
            da_dung_ct.add(ct)
            return ct


def tran(noi_den):
    return qd.TRAN_DEM.get(noi_den, qd.TRAN_MAC_DINH)


# ---- 1) Phiếu "sạch": 24 nhân viên, 12 người có hai phiếu trong tháng
ds = NV + rd.sample(NV, 12)
rd.shuffle(ds)
phieu = []
for i, (ma_nv, ten, phong) in enumerate(ds, 1):
    noi = rd.choice(NOI_DEN)
    so_ngay = rd.choices([1, 2, 3, 4, 5], [2, 4, 4, 2, 1])[0]
    tu = date(2026, 11, rd.randint(2, 24))
    dong = []

    def them(loai, dien_giai, tien, bat_buoc_ct=False):
        ct = "" if (tien < qd.NGUONG_CHUNG_TU and rd.random() < 0.5
                    and not bat_buoc_ct) else so_ct()
        dong.append({"loai": loai, "dien_giai": dien_giai, "tien": tien,
                     "ct": ct})

    for chieu in ("Chiều đi", "Chiều về"):
        if noi in XA:
            them("Vé máy bay", chieu, rd.randrange(12, 33) * 100_000)
        else:
            them("Vé tàu xe", chieu, rd.randrange(15, 61) * 10_000)
    for _ in range(rd.randint(1, 3)):
        them("Taxi", rd.choice(["Sân bay, khách sạn", "Đi gặp khách hàng",
                                "Về nhà ga"]), rd.randrange(8, 36) * 10_000)
    if so_ngay > 1:
        dem = so_ngay - 1
        gia = min(tran(noi), rd.randrange(45, 95) * 10_000)
        them("Khách sạn", f"{dem} đêm", gia * dem)
    if rd.random() < 0.4:
        them("Chi phí khác", rd.choice(["In ấn tài liệu", "Phí cầu đường",
                                        "Gửi hàng mẫu"]),
             rd.randrange(5, 46) * 10_000)
    uoc = sum(d["tien"] for d in dong) + qd.PHU_CAP_NGAY * so_ngay
    tam_ung = 0 if rd.random() < 0.25 else round(
        uoc * rd.uniform(0.6, 1.15) / 500_000) * 500_000
    phieu.append({"ma": f"PCT-2611-{i:03d}", "nv": ma_nv, "ten": ten,
                  "phong": phong, "noi": noi, "tu": tu,
                  "den": tu + timedelta(days=so_ngay - 1),
                  "muc_dich": rd.choice(MUC_DICH), "tam_ung": tam_ung,
                  "dong": dong, "lech_tong": 0})

# ---- 2) Cài lỗi. Mỗi dòng chỉ bị cài tối đa một lỗi để dễ đối chiếu.
chi_so = list(range(len(phieu)))
rd.shuffle(chi_so)
ngay_loi = chi_so[:2]                      # Đến ngày trước Từ ngày
ngay_chu = chi_so[2:8]                     # ngày gõ thành chữ
lech_tong = chi_so[8:10]                   # tổng cuối phiếu không khớp
dung = set()                               # các dòng đã cài lỗi

for k in ngay_loi:                         # gõ nhầm: đảo ngày đi và ngày về
    p = phieu[k]
    p["tu"], p["den"] = p["den"] + timedelta(days=1), p["tu"]
for k in lech_tong:
    phieu[k]["lech_tong"] = rd.choice([-200_000, 100_000, 300_000])


def ds_dong(dk):
    return [(p, d) for k, p in enumerate(phieu) if k not in ngay_loi
            for d in p["dong"] if (id(d) not in dung) and dk(p, d)]


def chon(n, dk):
    chon_ra = rd.sample(ds_dong(dk), n)
    dung.update(id(d) for _, d in chon_ra)
    return chon_ra


# 3 khách sạn vượt trần
vuot = rd.sample([p for k, p in enumerate(phieu) if k not in ngay_loi
                  and any(d["loai"] == "Khách sạn" for d in p["dong"])], 3)
for p in vuot:
    kh = next(d for d in p["dong"] if d["loai"] == "Khách sạn")
    dem = (p["den"] - p["tu"]).days
    kh["tien"] = tran(p["noi"]) * dem + rd.choice([150_000, 250_000, 400_000])
    kh["ct"] = kh["ct"] or so_ct()
    dung.add(id(kh))
lon = lambda p, d: d["tien"] >= qd.NGUONG_CHUNG_TU and d["loai"] != "Khách sạn"
# 4 khoản lớn thiếu số chứng từ
for _, d in chon(4, lon):
    d["ct"] = ""
# 1 số chứng từ bị dùng cho hai phiếu khác nhau
(pa, da), = chon(1, lon)
(pb, db), = chon(1, lambda p, d: lon(p, d) and p["ma"] != pa["ma"])
db["ct"] = da["ct"]
# 7 tên loại viết lệch, 1 loại lạ, 8 số tiền gõ thành chữ
LECH = {"Khách sạn": ["khach san", "KHÁCH SẠN "], "Taxi": ["taxi/grab", "Grab"],
        "Vé máy bay": ["ve may bay", "Vé MB"],
        "Vé tàu xe": ["Vé xe", "Vé tàu/xe"], "Chi phí khác": ["chi phi khac"]}
for _, d in chon(7, lambda p, d: d["loai"] != "Khách sạn"):
    d["loai"] = rd.choice(LECH[d["loai"]])
for _, d in chon(1, lambda p, d: d["loai"] == "Chi phí khác"):
    d["loai"] = "Tiếp khách"
for _, d in chon(8, lambda p, d: True):
    v = f"{d['tien']:,}".replace(",", ".")
    d["hien_thi"] = rd.choice([v, v + " đ", v + " đồng"])


# ---- 3) Ghi từng phiếu ra một file Excel riêng
def ghi_phieu(p, thu_muc):
    wb = Workbook()
    ws = wb.active
    ws.title = "Phiếu"
    ws["A1"] = "PHIẾU ĐỀ NGHỊ THANH TOÁN CÔNG TÁC PHÍ"
    ws["A2"] = "Công ty Cổ phần Bình Minh (giả định)"
    tu, den = p["tu"], p["den"]
    if p["ma"] in chu_ngay:
        tu, den = tu.strftime(qd.DINH_DANG_NGAY), den.strftime(
            qd.DINH_DANG_NGAY)
    nhan = [p["ma"], p["nv"], p["ten"], p["phong"], p["noi"], tu, den,
            p["muc_dich"], p["tam_ung"]]
    for r, (a, b) in enumerate(zip(qd.NHAN, nhan), 3):
        ws.cell(r, 1, a)
        o = ws.cell(r, 2, b)
        if isinstance(b, date):
            o.number_format = "dd/mm/yyyy"
    for c, t in enumerate(["Loại chi phí", "Diễn giải", "Số tiền",
                           "Số chứng từ"], 1):
        ws.cell(13, c, t)
    r = 14
    for d in p["dong"]:
        ws.cell(r, 1, d["loai"])
        ws.cell(r, 2, d["dien_giai"])
        ws.cell(r, 3, d.get("hien_thi", d["tien"]))
        ws.cell(r, 4, d["ct"] or None)
        r += 1
    ws.cell(r, 1, "Cộng")
    ws.cell(r, 3, sum(d["tien"] for d in p["dong"]) + p["lech_tong"])
    wb.save(thu_muc / f"{p['ma']}.xlsx")


chu_ngay = {phieu[k]["ma"] for k in ngay_chu}
thu_muc = Path("phieu")
thu_muc.mkdir(exist_ok=True)
for p in phieu:
    ghi_phieu(p, thu_muc)
# File tạm Excel tự sinh khi có người đang mở phiếu (tên bắt đầu bằng ~$)
(thu_muc / "~$PCT-2611-005.xlsx").write_bytes(b"\x00" * 165)

so = lambda x: f"{x:,}".replace(",", ".")
n_dong = sum(len(p["dong"]) for p in phieu)
print(f"Đã tạo {len(phieu)} phiếu trong thư mục phieu/ (dữ liệu giả lập, "
      "seed 83)")
print(f"{len(NV)} nhân viên, {len(PHONG)} phòng, {n_dong} dòng khoản chi, "
      f"kỳ {qd.KY}")
print("Các vấn đề cài sẵn để kiểm tra script:")
print(f"  Ngày gõ thành chữ          : {len(ngay_chu)} phiếu")
print("  Số tiền gõ thành chữ       : 8 dòng")
print("  Tên loại chi phí viết lệch : 7 dòng")
print("  Loại chi phí lạ            : 1 dòng")
print("  Khoản lớn thiếu chứng từ   : 4 dòng")
print("  Một chứng từ dùng 2 phiếu  : 1 cặp")
print(f"  Khách sạn vượt trần        : {len(vuot)} phiếu")
print(f"  Đến ngày trước Từ ngày     : {len(ngay_loi)} phiếu")
print(f"  Tổng cuối phiếu bị lệch    : {len(lech_tong)} phiếu")
print(f"  File tạm ~$ trong thư mục  : 1 file")
