"""Hai cách làm tay hay gặp, chạy trên cùng sổ theo dõi, so với hàm lịch."""
from lich import lich_phan_bo, ten_thang, tien
from phan_bo import CUOI_NAM, DAU_NAM, FILE_VAO, NAM, doc_so

ds = doc_so(FILE_VAO)
print(f"Sổ theo dõi: {len(ds)} khoản · năm {NAM}")

# Cách 1: làm tròn số tiền mỗi tháng, dùng cho mọi tháng
lech = [round(k["so_tien"] / k["so_thang"]) * k["so_thang"] - k["so_tien"]
        for k in ds]
print("Cách 1: làm tròn số tiền mỗi tháng rồi dùng cho mọi tháng")
print(f"  Khoản không khớp số tiền gốc: {sum(x != 0 for x in lech)}/{len(ds)}"
      f" · thừa {sum(x for x in lech if x > 0)} đ, "
      f"thiếu {-sum(x for x in lech if x < 0)} đ")

# Cách 2: kéo công thức "số tiền / số tháng" sang đủ 12 cột của năm,
# không dừng ở tháng phân bổ cuối cùng
thua, so_khoan, am, chi_tiet = 0, 0, 0, []
for k in ds:
    lich = lich_phan_bo(k["so_tien"], k["so_thang"], k["bat_dau"])
    dung = sum(v for t, v in lich.items() if DAU_NAM <= t <= CUOI_NAM)
    dau_ky = k["so_tien"] - sum(v for t, v in lich.items() if t < DAU_NAM)
    tu = max(k["bat_dau"], DAU_NAM)
    keo = round(k["so_tien"] / k["so_thang"]) * (CUOI_NAM - tu + 1)
    if keo - dung > k["so_thang"]:              # bỏ qua lệch làm tròn vài đồng
        thua += keo - dung
        so_khoan += 1
        am += dau_ky - keo < 0
        chi_tiet.append(f"    {k['ma']} hết PB {ten_thang(max(lich))}: "
                        f"ghi thừa {tien(keo - dung)} đ")
print(f"Cách 2: kéo công thức sang đủ 12 tháng năm {NAM}")
print(f"  Khoản bị phân bổ quá tháng cuối: {so_khoan}")
print("\n".join(chi_tiet))
print(f"  Chi phí năm {NAM} bị ghi thừa: {tien(thua)} đ")
print(f"  Khoản có số còn lại cuối năm bị âm: {am}")
lech_0, am_0 = 0, 0
for k in ds:
    lich = lich_phan_bo(k["so_tien"], k["so_thang"], k["bat_dau"])
    lech_0 += abs(sum(lich.values()) - k["so_tien"])
    am_0 += k["so_tien"] - sum(v for t, v in lich.items() if t <= CUOI_NAM) < 0
print(f"Hàm lịch phân bổ: lệch {lech_0} đ, khoản bị âm: {am_0}")
