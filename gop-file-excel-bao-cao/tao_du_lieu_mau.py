"""Tạo dữ liệu mẫu: 24 file Excel bán hàng của 4 chi nhánh, 6 tháng đầu 2026.

Dữ liệu là GIẢ, tạo ngẫu nhiên với seed cố định: chạy lại luôn ra y như cũ.
Mỗi file được cố tình làm "lộn xộn" giống file thật gửi qua Zalo, email.
"""
import calendar
import random
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook

rd = random.Random(2026)                        # seed cố định
THU_MUC = Path("du_lieu")
THU_MUC.mkdir(exist_ok=True)
for cu in THU_MUC.glob("*.xlsx"):               # xóa dữ liệu mẫu cũ (nếu có)
    cu.unlink()

# Mã chi nhánh: (kiểu tên file, các cách gõ tên chi nhánh, số đơn mỗi tháng)
CHI_NHANH = {
    "HN": ("HN_T{m:02d}_2026.xlsx", ["Hà Nội", "HN", "Ha Noi"], 58),
    "HCM": ("Bao cao HCM thang {m}.xlsx",
            ["HCM", "TP. Hồ Chí Minh", "Sài Gòn", "tp hcm"], 64),
    "DN": ("DaNang-2026-{m:02d}.xlsx", ["Đà Nẵng", "Da Nang", "ĐN"], 42),
    "CT": ("CT_doanhthu_T{m}.xlsx", ["Cần Thơ", "CT"], 33),
}
KIEU_TIEU_DE = [  # 4 kiểu dòng tên cột mà các chi nhánh từng dùng
    ["Ngày", "Mã đơn", "Chi nhánh", "Sản phẩm", "Số lượng", "Doanh thu"],
    ["Ngày bán", "Mã ĐH", "Chi Nhánh", "Tên hàng", "SL", "Doanh Thu (VNĐ)"],
    ["ngay", "ma_don", "chi_nhanh", "san_pham", "so_luong", "doanh_thu"],
    ["Ngày", "Số đơn hàng", "CN", "Mặt hàng", "Số lượng", "Thành tiền"],
]
# Sản phẩm: (đơn giá, số lượng ít nhất, nhiều nhất, độ phổ biến)
SAN_PHAM = {
    "Giấy A4": (385_000, 2, 15, 30), "Mực in": (450_000, 1, 8, 15),
    "Bút bi": (60_000, 5, 30, 20), "Bìa hồ sơ": (85_000, 5, 30, 12),
    "Sổ tay": (35_000, 5, 30, 10), "Băng keo": (18_000, 10, 50, 6),
    "Ghế xoay": (1_450_000, 1, 4, 3), "Kệ hồ sơ": (650_000, 1, 3, 4),
}
HE_SO_THANG = {1: 1.05, 2: 0.70, 3: 1.0, 4: 1.0, 5: 1.05, 6: 1.10}  # T2: Tết


def tien_dang_chu(so):
    return f"{so:,}".replace(",", ".")                # 1250000 -> '1.250.000'


def ghi_tien(so, thoi_quen):
    """Ghi số tiền theo 'thói quen' của người nhập file."""
    if thoi_quen == "so" and rd.random() < 0.92:
        return so                                     # số thật
    kieu = rd.choices(["cham", "phay", "dong"], weights=[8, 1, 1])[0]
    if kieu == "phay":
        return f"{so:,}"                              # '1,250,000' (chữ)
    if kieu == "dong":
        return tien_dang_chu(so) + " đ"               # '1.250.000 đ' (chữ)
    return tien_dang_chu(so)                          # '1.250.000' (chữ)


def tao_don(ma, m, so_don):
    """Danh sách đơn hàng thật của một chi nhánh trong tháng m."""
    n = round(so_don * HE_SO_THANG[m] * rd.uniform(0.9, 1.1))
    so_ngay = calendar.monthrange(2026, m)[1]
    ngay = sorted(datetime(2026, m, rd.randint(1, so_ngay)) for _ in range(n))
    ds = []
    for i, d in enumerate(ngay, start=1):
        sp = rd.choices(list(SAN_PHAM), [v[3] for v in SAN_PHAM.values()])[0]
        gia, it, nhieu, _ = SAN_PHAM[sp]
        sl = rd.randint(it, nhieu)
        ds.append({"ngay": d, "ma": f"{ma}-26{m:02d}-{i:03d}", "sp": sp,
                   "sl": sl, "tien": sl * gia})
    return ds


tk = {"don": 0, "tieu_de_phu": 0, "trung": 0, "y_het": 0, "dong_tong": 0,
      "dong_trong": 0, "o_tien": 0, "o_tien_chu": 0}
kieu_cot_da_dung, cach_go_da_dung = set(), set()
cuoi_thang_truoc = {}   # mã chi nhánh -> (đơn cuối tháng trước, dòng ghi)

for m in range(1, 7):
    for ma, (mau_ten, cach_go, so_don) in CHI_NHANH.items():
        # "Thói quen" riêng của người lập file tháng này
        tieu_de = rd.choice(KIEU_TIEU_DE)
        ten_cn = rd.choice(cach_go)
        ngay_la_chu = rd.random() < 0.5         # ngày gõ dạng chữ dd/mm/yyyy
        thoi_quen_tien = rd.choice(["so", "chu"])
        co_ghi_chu = rd.random() < 0.25

        def ghi_dong(don):
            ngay = don["ngay"]
            if ngay_la_chu:
                ngay = ngay.strftime("%d/%m/%Y")      # ngày dạng chữ
            dong = [ngay, don["ma"], ten_cn, don["sp"], don["sl"],
                    ghi_tien(don["tien"], thoi_quen_tien)]
            if co_ghi_chu:
                dong.append(rd.choice([None, None, "Giao gấp", "Khách quen"]))
            return dong

        cac_don = tao_don(ma, m, so_don)
        dong_goc = [ghi_dong(d) for d in cac_don]
        bang = list(zip(dong_goc, cac_don))     # (dòng ghi ra file, đơn thật)
        tk["don"] += len(cac_don)

        # Lỗi 1: dòng bị dán 2 lần (có khi y hệt, có khi gõ lại số tiền)
        for i in rd.sample(range(len(cac_don)), rd.choice([0, 1, 1, 2, 2, 3])):
            ban_sao = list(dong_goc[i])
            if rd.random() < 0.5:
                tien = cac_don[i]["tien"]
                la_so = isinstance(ban_sao[5], int)
                ban_sao[5] = tien_dang_chu(tien) if la_so else tien
            tk["trung"] += 1
            tk["y_het"] += ban_sao[:6] == dong_goc[i][:6]
            bang.insert(rd.randint(i + 1, len(bang)), (ban_sao, cac_don[i]))
        # Lỗi 2: đơn cuối tháng trước bị nhập lại vào file tháng này
        if ma in cuoi_thang_truoc and rd.random() < 0.35:
            don, dong_cu = cuoi_thang_truoc[ma]
            ban_sao = ghi_dong(don)
            tk["trung"] += 1
            tk["y_het"] += ban_sao[:6] == dong_cu[:6]
            bang.insert(0, (ban_sao, don))
        cuoi_thang_truoc[ma] = (cac_don[-1], dong_goc[-1])

        tk["o_tien"] += len(bang)
        tk["o_tien_chu"] += sum(isinstance(dong[5], str) for dong, _ in bang)
        tong_sl = sum(don["sl"] for _, don in bang)
        tong_tien = sum(don["tien"] for _, don in bang)

        # Lỗi 3: dòng trống chen giữa bảng
        if rd.random() < 0.35:
            for _ in range(rd.randint(1, 2)):
                bang.insert(rd.randint(1, len(bang) - 1), ([], None))
                tk["dong_trong"] += 1

        wb = Workbook()
        ws = wb.active
        # Lỗi 4: vài dòng tiêu đề phụ nằm phía trên bảng
        if rd.random() < 0.4:
            tk["tieu_de_phu"] += 1
            ws.append([f"BÁO CÁO BÁN HÀNG THÁNG {m:02d}/2026"])
            ws.append([f"Chi nhánh: {ten_cn}"])
            if rd.random() < 0.5:
                ws.append(["Người lập: kế toán chi nhánh"])
            ws.append([])
        ws.append(tieu_de + (["Ghi chú"] if co_ghi_chu else []))
        for dong, _ in bang:
            ws.append(dong)
        # Lỗi 5: dòng "Tổng cộng" ở cuối, cộng mọi dòng phía trên
        if rd.random() < 0.3:
            tk["dong_tong"] += 1
            ws.append(["Tổng cộng", None, None, None, tong_sl, tong_tien])
        wb.save(THU_MUC / mau_ten.format(m=m))
        kieu_cot_da_dung.add(tuple(tieu_de))
        cach_go_da_dung.add(ten_cn)


def vn(so):
    return f"{so:,}".replace(",", ".")


so_file = len(list(THU_MUC.glob("*.xlsx")))
print(f"Đã tạo {so_file} file Excel trong thư mục du_lieu "
      f"({len(CHI_NHANH)} chi nhánh x 6 tháng)")
print(f"Có {vn(tk['don'])} đơn hàng thật, cộng thêm các lỗi cố tình cài vào:")
print(f"  - {tk['tieu_de_phu']} file có dòng tiêu đề phụ nằm trên bảng")
print(f"  - {len(kieu_cot_da_dung)} kiểu đặt tên cột, "
      f"{len(cach_go_da_dung)} cách gõ tên chi nhánh")
print(f"  - {tk['trung']} dòng trùng mã đơn, trong đó "
      f"{tk['trung'] - tk['y_het']} dòng gõ lại khác định dạng")
print(f"  - {tk['dong_tong']} dòng 'Tổng cộng' cuối file, "
      f"{tk['dong_trong']} dòng trống chen giữa")
print(f"  - {vn(tk['o_tien_chu'])}/{vn(tk['o_tien'])} ô doanh thu "
      "lưu dạng CHỮ thay vì số")
