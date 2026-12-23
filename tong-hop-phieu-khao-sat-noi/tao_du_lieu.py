"""Tạo dữ liệu GIẢ LẬP cho video: một file CSV có cấu trúc giống file câu
trả lời tải về từ Google Form, và danh sách nhân sự theo phòng ban.
Seed cố định: chạy lại luôn ra đúng các con số như cũ."""
import csv
import datetime as dt
import random
from pathlib import Path

import cau_hinh as ch

rd = random.Random(2026)
Path("du_lieu").mkdir(exist_ok=True)

# Phòng ban: số người, xác suất trả lời, độ lệch điểm phúc lợi, đào tạo
PHONG = {
    "Kinh doanh": (42, 0.70, 0.0, 0.2),
    "Kế toán": (12, 0.92, 0.2, -0.3),
    "Hành chính – Nhân sự": (9, 1.00, 0.3, 0.1),
    "Kho vận": (28, 0.60, -0.4, -0.7),
    "Sản xuất": (64, 0.52, -0.8, -0.4),
    "Chăm sóc khách hàng": (18, 0.85, 0.1, 0.0),
}
# Xác suất chọn từng chủ đề đào tạo, theo thứ tự trong cau_hinh.py
UU_TIEN = {
    "Kinh doanh": [.35, .75, .45, .10, .40],
    "Kế toán": [.85, .20, .35, .05, .45],
    "Hành chính – Nhân sự": [.80, .45, .30, .20, .50],
    "Kho vận": [.30, .20, .10, .70, .35],
    "Sản xuất": [.15, .15, .10, .80, .25],
    "Chăm sóc khách hàng": [.40, .80, .30, .05, .45],
}
KHAC = ["Lái xe nâng", "Kế toán thuế", "Sơ cấp cứu", "Bán hàng trực tuyến"]
HINH_THUC = ["Trực tiếp tại công ty", "Trực tuyến", "Kết hợp cả hai"]
GOP_Y = [
    "Nhà xe ca đêm nên có thêm đèn",
    "Mong có lớp Excel vào buổi tối",
    "Phòng ăn ca hơi chật vào giờ cao điểm",
    "Đề nghị xem lại phụ cấp xăng xe",
    "Máy lạnh khu đóng gói hay hỏng",
    "Lịch đào tạo nên báo trước một tuần",
    "Cần thêm tủ đựng đồ cá nhân",
    "Muốn có buổi chia sẻ kinh nghiệm giữa các phòng",
    "Đồng phục nên có thêm áo khoác",
    "Quy trình xin nghỉ phép còn nhiều bước",
]
MO = dt.datetime(2026, 12, 1, 8, 0)
HET = dt.datetime(2026, 12, 15, 17, 30)
CAU = list(ch.COT)            # tên các câu hỏi, đúng thứ tự cột


def gio(t):                   # 1/12/2026 8:05:03
    return f"{t.day}/{t.month}/{t.year} {t.hour}:{t.minute:02d}:{t.second:02d}"


def diem(tb, dem):            # thang 1-5, 3% bỏ trống (câu không bắt buộc)
    if rd.random() < 0.03:
        dem["o_trong"] += 1
        return ""
    return str(min(5, max(1, round(rd.gauss(tb, 0.9)))))


def phieu(ma, phong, t, dem):
    _, _, lech_pl, lech_dt = PHONG[phong]
    chon = [lc for lc, p in zip(ch.LUA_CHON_DAO_TAO, UU_TIEN[phong])
            if rd.random() < p]
    if rd.random() < 0.07:
        chon.append(rd.choice(KHAC))          # ô "Khác" tự ghi, nằm cuối
    chon = chon or [ch.LUA_CHON_DAO_TAO[4]]
    tra_loi = [gio(t), ma, phong, diem(3.9, dem), diem(3.3 + lech_pl, dem),
               diem(3.2 + lech_dt, dem), ", ".join(chon),
               rd.choice(HINH_THUC),
               rd.choice(GOP_Y) if rd.random() < 0.3 else ""]
    return dict(zip(CAU, tra_loi))


def go_lech(ma, dem):         # mã NV gõ tay: chữ thường, thêm dấu cách
    if rd.random() < 0.12:
        dem["ma_lech"] += 1
        return rd.choice([ma.lower(), "NV " + ma[2:], f" {ma} "])
    return ma


def luc_nao():
    return MO + dt.timedelta(seconds=rd.randint(0, int((HET - MO).total_seconds())))


dem = {"o_trong": 0, "ma_lech": 0}
nhan_su, dong = [], []
for phong, (so_nguoi, *_ ) in PHONG.items():
    for _ in range(so_nguoi):
        nhan_su.append((f"NV{len(nhan_su) + 1:03d}", phong))

da_tra_loi = []
for ma, phong in nhan_su:
    if rd.random() < PHONG[phong][1]:
        t = luc_nao()
        dong.append(phieu(go_lech(ma, dem), phong, t, dem))
        da_tra_loi.append((ma, phong, t))

# 11 người gửi lại phiếu lần 2 (sửa ý kiến), sau lần đầu 1-72 giờ
gui_lai = rd.sample(da_tra_loi, 11)
for ma, phong, t in gui_lai:
    t2 = min(t + dt.timedelta(minutes=rd.randint(60, 72 * 60)), HET)
    dong.append(phieu(go_lech(ma, dem), phong, t2, dem))

# 2 mã NV gõ sai, không có trong danh sách nhân sự
for ma, phong in [("NV218", "Kho vận"), ("NV1O7", "Sản xuất")]:
    dong.append(phieu(ma, phong, luc_nao(), dem))

# 3 phiếu thử của phòng nhân sự trước ngày mở khảo sát
for i in range(3):
    t = dt.datetime(2026, 11, 30, 15, 10 + 7 * i, 5 * i)
    dong.append(phieu(["TEST", "TEST1", "TEST2"][i], "Hành chính – Nhân sự",
                      t, dem))

dong.sort(key=lambda r: dt.datetime.strptime(r["Dấu thời gian"],
                                             ch.DINH_DANG_GIO))
with open(ch.FILE_KHAO_SAT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=CAU)
    w.writeheader()
    w.writerows(dong)
with open(ch.FILE_NHAN_SU, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã NV", "Phòng ban"])
    w.writerows(nhan_su)

co_phay = sum(any(lc in r[CAU[6]] for lc in ch.LUA_CHON_DAO_TAO[:2])
              for r in dong)
print("Dữ liệu GIẢ LẬP (seed 2026), không phải dữ liệu thật của ai")
print(f"  {ch.FILE_NHAN_SU}: {len(nhan_su)} nhân viên, {len(PHONG)} phòng ban")
print(f"  {ch.FILE_KHAO_SAT}: {len(dong)} dòng, {len(CAU)} cột")
print("Lỗi cài sẵn trong file khảo sát:")
print("  3 phiếu thử gửi ngày 30/11/2026, trước ngày mở khảo sát")
print(f"  {len(gui_lai)} người gửi phiếu 2 lần")
print(f"  {dem['ma_lech']} mã NV gõ lệch (chữ thường, thừa dấu cách)")
print("  2 mã NV không có trong danh sách nhân sự")
print(f"  {dem['o_trong']} ô thang điểm bỏ trống")
print(f"  {co_phay} ô hộp kiểm chứa lựa chọn có dấu phẩy bên trong")
