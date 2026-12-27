"""Tạo file báo cáo quý 3/2026 thô: 8 sheet, chưa có mục lục, chưa định dạng.

Dữ liệu giả lập của "Công ty TNHH Thương mại Gia Phát" (tên giả định),
sinh bằng seed cố định nên chạy lại vẫn ra đúng như cũ.
"""
import random
from datetime import date, timedelta

import pandas as pd

rng = random.Random(2026)
DAU, CUOI = date(2026, 7, 1), date(2026, 9, 30)
SO_NGAY = (CUOI - DAU).days + 1


def ngay_ngau_nhien():
    return DAU + timedelta(days=rng.randrange(SO_NGAY))


def so_vn(n):
    return f"{n:,}".replace(",", ".")


TINH = ["Hà Nội", "Hải Phòng", "Đà Nẵng", "Cần Thơ", "Biên Hòa"]
NHOM = ["Gia dụng", "Văn phòng phẩm", "Thiết bị điện", "Đồ nhựa"]
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi"]
DEM = ["Văn", "Thị", "Minh", "Ngọc", "Quốc", "Thanh", "Hữu", "Thu"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hà", "Khoa", "Lan", "Nam",
       "Phúc", "Quân", "Trang", "Vy", "Yến"]

# 1) Doanh thu: 420 đơn
dt = sorted((ngay_ngau_nhien() for _ in range(420)))
doanh_thu = pd.DataFrame({
    "Ngày": dt,
    "Mã đơn": [f"GP26-{i:04d}" for i in range(1, 421)],
    "Tỉnh/thành": [rng.choice(TINH) for _ in dt],
    "Nhóm hàng": [rng.choice(NHOM) for _ in dt],
    "Doanh thu": [rng.randrange(500, 45000) * 1000 for _ in dt],
})

# 2) Chi phí: 180 khoản
NHOM_CP = {"Vận chuyển": "Cước giao hàng", "Thuê kho": "Tiền thuê kho",
           "Quảng cáo": "Chi phí quảng cáo", "Điện nước": "Điện nước kho",
           "Văn phòng": "Văn phòng phẩm"}
cp_ngay = sorted(ngay_ngau_nhien() for _ in range(180))
cp_nhom = [rng.choice(list(NHOM_CP)) for _ in cp_ngay]
chi_phi = pd.DataFrame({
    "Ngày": cp_ngay,
    "Nhóm chi phí": cp_nhom,
    "Nội dung": [NHOM_CP[n] for n in cp_nhom],
    "Số tiền": [rng.randrange(200, 18000) * 1000 for _ in cp_ngay],
})

# 3) Công nợ phải thu: 46 hóa đơn
cong_no = pd.DataFrame({
    "Khách hàng": [f"Công ty {rng.choice(['TNHH', 'CP'])} "
                   f"{rng.choice(TEN)} {rng.choice(['Phát', 'Tiến', 'Lộc'])}"
                   for _ in range(46)],
    "Số hóa đơn": [f"HD{2600 + i}" for i in range(46)],
    "Hạn thanh toán": [CUOI + timedelta(days=rng.randrange(-40, 40))
                       for _ in range(46)],
    "Còn nợ": [rng.randrange(2000, 90000) * 1000 for _ in range(46)],
})

# 4) Tồn kho: 72 mã hàng
ton_kho = pd.DataFrame({
    "Mã hàng": [f"SP{i:03d}" for i in range(1, 73)],
    "Nhóm hàng": [rng.choice(NHOM) for _ in range(72)],
    "Số lượng": [rng.randrange(0, 600) for _ in range(72)],
    "Đơn giá vốn": [rng.randrange(15, 900) * 1000 for _ in range(72)],
})

# 5) Nhân sự: 34 người
nhan_su = pd.DataFrame({
    "Mã NV": [f"NV{i:03d}" for i in range(1, 35)],
    "Họ tên": [f"{rng.choice(HO)} {rng.choice(DEM)} {rng.choice(TEN)}"
               for _ in range(34)],
    "Phòng ban": [rng.choice(["Kinh doanh", "Kho vận", "Kế toán",
                              "Hành chính"]) for _ in range(34)],
    "Ngày vào làm": [date(2019, 1, 1) + timedelta(days=rng.randrange(2400))
                     for _ in range(34)],
})

# 6) Hàng trả lại: 29 dòng, mã đơn lấy từ sheet Doanh thu
ma_tra = rng.sample(list(doanh_thu["Mã đơn"]), 29)
tra_lai = pd.DataFrame({
    "Ngày": sorted(ngay_ngau_nhien() for _ in ma_tra),
    "Mã đơn": ma_tra,
    "Lý do": [rng.choice(["Lỗi sản phẩm", "Giao nhầm hàng", "Khách đổi ý"])
              for _ in ma_tra],
    "Giá trị": [rng.randrange(300, 12000) * 1000 for _ in ma_tra],
})

# 7) Tổng hợp tháng: số liệu tính từ hai sheet trên, dòng cuối là công thức
thang = []
for m in (7, 8, 9):
    thu = int(doanh_thu[[d.month == m for d in doanh_thu["Ngày"]]]
              ["Doanh thu"].sum())
    chi = int(chi_phi[[d.month == m for d in chi_phi["Ngày"]]]
              ["Số tiền"].sum())
    thang.append([f"Tháng {m}/2026", thu, chi, thu - chi])
tong_hop = pd.DataFrame(thang, columns=["Tháng", "Doanh thu", "Chi phí",
                                        "Thu trừ chi"]).astype(object)
tong_hop.loc[len(tong_hop)] = ["Cộng quý 3", "=SUM(B2:B4)", "=SUM(C2:C4)",
                               "=SUM(D2:D4)"]

# 8) Ghi chú
ghi_chu = pd.DataFrame({
    "Mục": ["Kỳ báo cáo", "Đơn vị tiền", "Doanh thu", "Chi phí", "Công nợ",
            "Dữ liệu"],
    "Nội dung": ["01/07/2026 đến 30/09/2026", "Đồng (VNĐ), không có phần lẻ",
                 "Theo ngày xuất đơn", "Theo ngày phát sinh",
                 "Tính đến 30/09/2026", "Giả lập, không phải số liệu thật"],
})

THU_TU = {"Tổng hợp tháng": tong_hop, "Doanh thu": doanh_thu,
          "Chi phí": chi_phi, "Công nợ phải thu": cong_no,
          "Tồn kho": ton_kho, "Nhân sự": nhan_su, "Hàng trả lại": tra_lai,
          "Ghi chú": ghi_chu}

with pd.ExcelWriter("bao_cao_tho.xlsx", engine="openpyxl",
                    date_format="dd/mm/yyyy",
                    datetime_format="dd/mm/yyyy") as ghi:
    for ten, bang in THU_TU.items():
        bang.to_excel(ghi, sheet_name=ten, index=False)

print("Đã tạo bao_cao_tho.xlsx (dữ liệu giả lập, seed cố định)")
for ten, bang in THU_TU.items():
    print(f"  {ten:<17} {so_vn(len(bang)):>4} dòng x {len(bang.columns)} cột")
tong = int(doanh_thu["Doanh thu"].sum())
print(f"Tổng doanh thu sheet Doanh thu: {so_vn(tong)} đ")
