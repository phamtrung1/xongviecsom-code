"""Tạo 8 file công nợ khách hàng giả lập, mỗi chi nhánh đặt tên cột một kiểu.

Dữ liệu tổng hợp với seed cố định: tên cửa hàng, số điện thoại, email đều
là giả, không phải của ai. Chạy lại luôn ra đúng các file như nhau.
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(94)
THU_MUC = Path("du_lieu")
THU_MUC.mkdir(exist_ok=True)

LOAI = ["Tạp hóa", "Cửa hàng", "Đại lý", "Nhà thuốc", "Siêu thị mini"]
TEN = ["Minh Anh", "Phúc Lộc", "Thanh Hà", "Hoàng Long", "Bảo Ngọc",
       "Tân Phát", "Hồng Nhung", "Gia Huy", "An Khang", "Kim Oanh",
       "Đức Thịnh", "Thu Trang", "Quốc Bảo", "Ngọc Lan", "Hải Đăng",
       "Mai Linh", "Trường Thành", "Bình Minh", "Hưng Thịnh", "Phương Nam"]
DAU_SO = ["090", "091", "093", "094", "097", "098", "086", "077", "035"]

# (tên file, tỉnh, ký hiệu mã KH, kiểu ghi SĐT, tên 7 cột theo thứ tự chuẩn:
#  mã KH, tên KH, SĐT, email, tỉnh, số tiền nợ, hạn thanh toán)
CHI_NHANH = [
    ("CongNo_HaNoi_T11.xlsx", "Hà Nội", "HN", "chu",
     ["Mã KH", "Tên khách hàng", "SĐT", "Email", "Tỉnh/Thành",
      "Số tiền nợ", "Hạn thanh toán"]),
    ("Cong no Hai Phong thang 11.xlsx", "Hải Phòng", "HP", "so",
     ["Mã khách hàng", "Họ và tên", "Số điện thoại", "E-mail", "Tỉnh",
      "Công nợ (VNĐ)", "Hạn TT"]),
    ("congno_danang_112026.xlsx", "Đà Nẵng", "DN", "cham",
     ["MaKH", "TenKH", "So_DT", "Email", "TinhThanh", "SoTienNo",
      "HanThanhToan"]),
    ("NhaTrang_AR_Nov.xlsx", "Khánh Hòa", "NT", "quoc_te",
     ["Customer ID", "Customer Name", "Phone", "Email", "Province",
      "Amount Due", "Due Date"]),
    ("CN HCM - cong no T11.xlsx", "TP. Hồ Chí Minh", "SG", "hai_so",
     ["Mã KH", "Khách hàng", "Di động", "Thư điện tử", "Tỉnh/TP",
      "Dư nợ", "Ngày đến hạn"]),
    ("BienHoa_T11.xlsx", "Đồng Nai", "BH", "cach",
     ["Mã KH", "Tên KH", "Số ĐT", "Emai", "Tỉnh thành",
      "Số tiền còn nợ", "Hạn thanh toán"]),
    ("Can Tho T11.xlsx", "Cần Thơ", "CT", "so",
     ["Mã KH", "Tên khách", "SĐT KH", "Mail", "Tỉnh/Thành phố",
      "Nợ còn lại", "Hạn thanh toán"]),
    ("Vinh_congno.xlsx", "Nghệ An", "VI", "gach",
     ["Mã số KH", "Tên khách hàng", "Phone number", "Địa chỉ email",
      "Tỉnh/Thành", "Số tiền phải thu", "Hạn thanh toán"]),
]


def ghi_sdt(so, kieu):
    """so = '0912345678' -> ghi theo thói quen của từng chi nhánh."""
    if kieu == "so":          # ô số: Excel làm mất số 0 ở đầu
        return int(so)
    if kieu == "cham":
        return f"{so[:4]}.{so[4:7]}.{so[7:]}"
    if kieu == "quoc_te":
        return f"+84 {so[1:4]} {so[4:7]} {so[7:]}"
    if kieu == "cach":
        return f"{so[:3]} {so[3:6]} {so[6:]}"
    if kieu == "gach":
        return f"{so[:4]}-{so[4:7]}-{so[7:]}"
    return so


tong_no, tong_dong, so_loi_sdt = 0, 0, 0
ten_cot_goc = set()
for ten_file, tinh, ky_hieu, kieu, cot in CHI_NHANH:
    dong = []
    for i in range(random.randint(38, 72)):
        sdt = random.choice(DAU_SO) + f"{random.randint(0, 9999999):07d}"
        if random.random() < 0.02:            # gõ thiếu một chữ số
            sdt, so_loi_sdt = sdt[:-1], so_loi_sdt + 1
            gia_tri_sdt = sdt
        else:
            gia_tri_sdt = ghi_sdt(sdt, kieu)
        no = random.randint(2, 150) * 100_000 + random.choice([0, 50_000])
        han = date(2026, 12, 1) + timedelta(days=random.randint(0, 60))
        email = (f"kh{ky_hieu.lower()}{i + 1:03d}@vidu.vn"
                 if random.random() < 0.7 else None)
        ten_kh = f"{random.choice(LOAI)} {random.choice(TEN)}"
        dong.append([f"{ky_hieu}{i + 1:04d}", ten_kh, gia_tri_sdt, email,
                     tinh, no, pd.Timestamp(han)])
        tong_no += no
    bang = pd.DataFrame(dong, columns=cot)
    if ky_hieu == "SG":   # HCM: thêm cột ĐT bàn, một số khách chỉ có số bàn
        ban = [f"028{random.randint(0, 99999999):08d}" for _ in dong]
        chi_co_ban = [random.random() < 0.15 for _ in dong]
        bang.insert(3, "ĐT bàn", [b if c or random.random() < 0.3 else None
                                  for b, c in zip(ban, chi_co_ban)])
        bang.loc[chi_co_ban, "Di động"] = None
    if ky_hieu == "BH":   # Biên Hòa: thêm STT, tiền đã thu, ghi chú
        bang.insert(0, "STT", range(1, len(bang) + 1))
        bang.insert(7, "Số tiền đã thu",
                    [random.randint(0, 40) * 100_000 for _ in dong])
        bang["Ghi chú"] = ""
    if ky_hieu == "CT":   # Cần Thơ: thứ tự cột bị đảo
        bang = bang[[cot[6]] + cot[:6]]
    bang.to_excel(THU_MUC / ten_file, index=False)
    ten_cot_goc |= set(bang.columns)
    tong_dong += len(bang)
    print(f"  {ten_file:<34} {len(bang):>3} dòng, {len(bang.columns):>2} cột")

print(f"Đã tạo {len(CHI_NHANH)} file, tổng {tong_dong} dòng công nợ")
print(f"Số tên cột khác nhau trên cả 8 file: {len(ten_cot_goc)}")
print(f"Tổng công nợ thật (đáp án để đối chiếu): "
      f"{tong_no:,} đồng".replace(",", "."))
print(f"Số SĐT cố ý gõ thiếu một chữ số: {so_loi_sdt}")
