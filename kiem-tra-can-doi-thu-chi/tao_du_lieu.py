"""Tạo sổ quỹ tiền mặt GIẢ LẬP tháng 11/2026 của một công ty giả định.

Dữ liệu tổng hợp, seed cố định 82, nên chạy lại lúc nào cũng ra đúng các con
số. Cố tình cài sẵn những lỗi hay gặp khi ghi sổ quỹ để thử script kiểm tra.
"""
import csv
import random
from datetime import date
from pathlib import Path

import quy_dinh as qd

rd = random.Random(82)
NGAY = [date(2026, 11, d) for d in range(2, 31)
        if date(2026, 11, d).weekday() != 6]            # bỏ Chủ nhật
THU = ["Thu tiền bán hàng lẻ", "Khách thanh toán đơn hàng",
       "Thu hoàn tạm ứng", "Thu tiền đặt cọc"]
CHI = ["Mua văn phòng phẩm", "Chi phí vận chuyển", "Tiền điện nước",
       "Sửa chữa nhỏ", "Tiếp khách", "Mua vật tư", "Chi phí vệ sinh",
       "Tạm ứng công tác"]
# chỉ số ngày -> khoản chi lớn (trả lương) và khoản thu lớn (rút tiền gửi
# ngân hàng nhập quỹ)
CHI_LON = {3: 52_000_000, 8: 58_000_000, 12: 60_000_000, 17: 56_000_000,
           22: 62_000_000}
THU_LON = {5: 55_000_000, 10: 61_000_000, 12: 62_000_000, 19: 59_000_000,
           24: 65_000_000}
CHI_DAU_NGAY = {12}          # ngày này khoản chi lớn được ghi trước khoản thu

dong = []                    # (ngày, PT/PC, diễn giải, số tiền)
for i, ngay in enumerate(NGAY):
    thu = [(qd.TIEN_TO_THU, rd.choice(THU), rd.randrange(1_000_000, 7_000_000, 50_000))
           for _ in range(rd.randint(1, 2))]
    chi = [(qd.TIEN_TO_CHI, rd.choice(CHI), rd.randrange(500_000, 5_500_000, 50_000))
           for _ in range(rd.randint(1, 3))]
    if i in THU_LON:
        thu.append((qd.TIEN_TO_THU, "Rút tiền gửi ngân hàng nhập quỹ", THU_LON[i]))
    if i in CHI_LON:
        lon = (qd.TIEN_TO_CHI, "Chi trả lương nhân viên", CHI_LON[i])
        chi = [lon] + chi if i in CHI_DAU_NGAY else chi + [lon]
    cac = chi + thu if i in CHI_DAU_NGAY else thu + chi
    dong += [(ngay, *x) for x in cac]

# Đánh số chứng từ theo thứ tự ghi sổ: PT001.., PC001..
dem = {qd.TIEN_TO_THU: 0, qd.TIEN_TO_CHI: 0}
so_quy = []                  # [ngày, số CT, diễn giải, thu, chi]
for ngay, loai, dien_giai, tien in dong:
    dem[loai] += 1
    so_ct = f"{loai}{dem[loai]:03d}"
    so_quy.append([ngay, so_ct, dien_giai,
                   tien if loai == qd.TIEN_TO_THU else "",
                   tien if loai == qd.TIEN_TO_CHI else ""])

# --- Cài sẵn lỗi ghi sổ ---
chi_nho = [r for r in so_quy if r[1].startswith("PC") and r[4] < 1_500_000]
bo = rd.sample(chi_nho, 2)                       # 2 phiếu chi không có trong sổ
so_quy = [r for r in so_quy if r not in bo]
phieu_trung = rd.choice([r for r in so_quy if r[1].startswith("PC")][10:30])
so_quy.insert(so_quy.index(phieu_trung) + 1, list(phieu_trung))   # ghi 2 lần
sai_cot = rd.choice([r for r in so_quy if r[1].startswith("PC")][30:45])
sai_cot[3], sai_cot[4] = sai_cot[4], ""          # tiền chi gõ vào cột Thu
trong = rd.choice([r for r in so_quy if r[1].startswith("PT")][20:30])
trong[3] = ""                                    # phiếu thu bỏ trống số tiền
so_quy.append([date(2026, 12, 3), f"PC{dem[qd.TIEN_TO_CHI] + 1:03d}",
               "Chi tạm ứng ghi sớm", "", 1_200_000])

Path("du_lieu").mkdir(exist_ok=True)
with open("du_lieu/so_quy_T11_2026.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(list(qd.COT.values()))
    for ngay, so_ct, dien_giai, thu, chi in so_quy:
        w.writerow([ngay.strftime(qd.DINH_DANG_NGAY), so_ct, dien_giai, thu, chi])

# Kiểm kê tiền mặt 3 lần trong tháng: số đếm thực tế = tồn theo sổ + chênh lệch
ton, ton_ngay = qd.TON_DAU_KY, {}
for ngay, so_ct, _, thu, chi in so_quy:
    if ngay <= qd.KY_CUOI:
        ton += (thu or 0) - (chi or 0)
        ton_ngay[ngay] = ton
ngay_kk = [NGAY[11], NGAY[21], NGAY[-1]]
lech = [0, 200_000, -500_000]                    # khớp, thừa, thiếu
with open(qd.FILE_KIEM_KE, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(qd.COT_KIEM_KE)
    for ngay, l in zip(ngay_kk, lech):
        w.writerow([ngay.strftime(qd.DINH_DANG_NGAY), ton_ngay[ngay] + l])

so = lambda x: f"{x:,}".replace(",", ".")
print("Đã tạo du_lieu/so_quy_T11_2026.csv và du_lieu/kiem_ke.csv")
print("(dữ liệu giả lập, công ty giả định, seed 82)")
print(f"{so(len(so_quy))} dòng sổ quỹ, tồn đầu kỳ {so(qd.TON_DAU_KY)} đồng")
print("Các vấn đề cài sẵn để kiểm tra script:")
print("  Phiếu chi không có trong sổ : 2 phiếu")
print("  Ghi trùng một phiếu chi     : 1 phiếu")
print("  Tiền chi gõ nhầm sang cột Thu: 1 dòng")
print("  Phiếu thu bỏ trống số tiền  : 1 dòng")
print("  Phiếu ghi ngày ngoài kỳ     : 1 dòng")
print("Kiểm kê tiền mặt: 3 lần (khớp, thừa 200.000, thiếu 500.000)")
