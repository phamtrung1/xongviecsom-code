"""Mô phỏng 14 buổi sáng: lịch gọi bao_cao_sang.py lúc 07:30 mỗi ngày.

Không chờ 14 ngày thật: mỗi buổi sáng, script được gọi đúng như trình lập lịch
gọi (thư mục khác, môi trường tối thiểu), kèm --luc để giả lập ngày giờ.
Kịch bản cài sẵn: file đến muộn, máy tắt 3 buổi, một file sai mẫu,
một file bị xuất lại lần hai và một buổi script được gọi hai lần.
"""
import csv
import shutil
from datetime import datetime, timedelta
from pathlib import Path

from chay_nhu_lich import chay

SB = Path("mo_phong")                       # thư mục dự án giả lập
if SB.exists():
    shutil.rmtree(SB)
(SB / "hop_thu").mkdir(parents=True)
shutil.copy("bao_cao_sang.py", SB)

THU = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
dt = lambda s: datetime.strptime(s, "%d/%m/%Y %H:%M")

# Lịch đến của file: phần mềm xuất file ngày D lúc 21:00 tối ngày D
den = []
for p in sorted(Path("nguon").glob("don_hang_*.csv")):
    d = datetime.strptime(p.stem[-10:], "%Y-%m-%d")
    luc = d.replace(hour=21)
    if d.day == 2:
        luc = dt("03/12/2026 09:00")        # file ngày 02/12 xuất muộn
    if d.day == 11:
        den.append((luc, Path("nguon/sai_mau") / p.name))   # bản sai mẫu
        luc = dt("14/12/2026 08:00")        # kế toán xuất lại bản đúng
    den.append((luc, p))
# Sáng 15/12 có người xuất lại file ngày 14/12 lần nữa, rồi bấm chạy thử
den.append((dt("15/12/2026 07:40"), Path("nguon/don_hang_2026-12-14.csv")))
den.sort()

MAY_TAT = {"06/12", "10/12", "13/12"}       # 2 Chủ nhật + 1 buổi mất điện
lich_su = []
sang = dt("02/12/2026 07:30")
print("Lịch: 07:30 mỗi ngày · mô phỏng 02/12 đến 15/12/2026")
print(f"{'Buổi sáng':<15}{'Máy':<5}{'Mã':<4}Kết quả")
while sang <= dt("15/12/2026 07:30"):
    lan_goi = [sang] if sang.day != 15 else [sang, sang.replace(minute=45)]
    for luc in lan_goi:
        while den and den[0][0] <= luc:      # file đã đến trước giờ chạy
            _, p = den.pop(0)
            shutil.copy(p, SB / "hop_thu" / p.name)
        nhan = f"{THU[luc.weekday()]} {luc:%d/%m %H:%M}"
        if f"{luc:%d/%m}" in MAY_TAT:
            print(f"{nhan:<15}{'tắt':<5}{'-':<4}không chạy")
            lich_su.append([nhan, "tắt", "-", "không chạy"])
            continue
        ma, ra, _ = chay(SB / "bao_cao_sang.py", "--luc",
                         f"{luc:%d/%m/%Y %H:%M}")
        dem = lambda muc: sum(f"[{muc}]" in d for d in ra.splitlines())
        kq = [f"{dem('XONG')} báo cáo"]
        if dem("BỎ QUA"):
            kq.append(f"{dem('BỎ QUA')} bỏ qua")
        if dem("LỖI"):
            kq.append(f"{dem('LỖI')} file lỗi")
        if dem("CẢNH BÁO"):
            kq.append("thiếu file hôm qua")
        print(f"{nhan:<15}{'bật':<5}{ma:<4}{', '.join(kq)}")
        lich_su.append([nhan, "bật", ma, ", ".join(kq)])
    sang += timedelta(days=1)

with open(SB / "lich_su_chay.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([["Buổi sáng", "Máy", "Mã thoát", "Kết quả"]]
                            + lich_su)
chay_that = [r for r in lich_su if r[1] == "bật"]
tong_hop = list(csv.DictReader(open(SB / "bao_cao/tong_hop_ngay.csv",
                                    encoding="utf-8")))
ngay = [r["Ngày"] for r in tong_hop]
print(f"Lịch gọi {len(lich_su)} lần: máy tắt {len(lich_su) - len(chay_that)},"
      f" chạy {len(chay_that)}"
      f" (mã 0: {sum(r[2] == 0 for r in chay_that)},"
      f" mã 1: {sum(r[2] == 1 for r in chay_that)})")
print(f"Báo cáo đã tạo: {len(list((SB / 'bao_cao').glob('*.xlsx')))} file,"
      f" tổng hợp {len(ngay)} dòng, ngày trùng: {len(ngay) - len(set(ngay))}")
print(f"Hộp thư còn: {len(list((SB / 'hop_thu').glob('*.csv')))} file")
