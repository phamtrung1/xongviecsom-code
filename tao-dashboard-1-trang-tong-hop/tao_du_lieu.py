"""Tạo file nhật ký đơn hàng giả lập (seed cố định) cho nhóm bán hàng 6 người,
từ 30/11/2026 đến 16/12/2026. Cố ý cài: dòng nhập trùng, đơn hủy viết
nhiều kiểu, một người nghỉ 2 ngày, thứ Bảy tuần 50 bán chậm."""
import random
from datetime import date, timedelta

import pandas as pd

random.seed(62)
NV = ["Hoàng Bảo Ngọc", "Lý Minh Khang", "Phan Thu Trang",
      "Đinh Quốc Bảo", "Mai Anh Thư", "Tô Văn Lực"]
SP = {"Nồi chiên không dầu": 2_190_000, "Máy lọc không khí": 3_450_000,
      "Bình giữ nhiệt": 289_000, "Chảo chống dính 26cm": 459_000,
      "Máy xay sinh tố": 1_290_000, "Bộ dao inox 5 món": 615_000,
      "Quạt tích điện": 899_000, "Ấm siêu tốc 1,7L": 349_000}
TY_LE_HUY = {49: 0.04, 50: 0.09, 51: 0.05}

dong, so = [], 1201
ngay = date(2026, 11, 30)
while ngay <= date(2026, 12, 16):
    tuan, thu = ngay.isocalendar().week, ngay.isoweekday()
    n = {6: 13, 7: 12}.get(thu, 9) + random.randint(-2, 2)
    if tuan == 50 and thu == 6:
        n = 6                                   # thứ Bảy tuần 50 bán chậm
    for _ in range(n):
        nv = random.choice(NV)
        if nv == "Tô Văn Lực" and tuan == 50 and thu in (4, 5):
            nv = random.choice(NV[:5])          # nghỉ phép thứ Năm, thứ Sáu
        sp = random.choices(list(SP), weights=[3, 2, 5, 4, 3, 3, 3, 4])[0]
        sl = random.choices([1, 2, 3], weights=[7, 2, 1])[0]
        huy = random.random() < TY_LE_HUY[tuan]
        tt = random.choice(["Hủy", "hủy ", "Đã hủy"]) if huy else "Hoàn thành"
        dong.append([f"AP-{so}", pd.Timestamp(ngay), nv, sp, sl,
                     sl * SP[sp], tt])
        so += 1
    ngay += timedelta(days=1)

don_that = len(dong)
for i in sorted(random.sample(range(len(dong)), 7), reverse=True):
    dong.insert(i + 1, list(dong[i]))           # chép từ nhóm chat 2 lần

df = pd.DataFrame(dong, columns=["Mã đơn", "Ngày", "Nhân viên", "Sản phẩm",
                                 "Số lượng", "Thành tiền", "Trạng thái"])
df.to_excel("don_hang.xlsx", sheet_name="Đơn hàng", index=False)
huy = df.drop_duplicates("Mã đơn")["Trạng thái"].str.contains("ủy")
print("Đã tạo don_hang.xlsx (dữ liệu giả lập, seed 62)")
print(f"  Từ 30/11/2026 đến 16/12/2026: {don_that} đơn, {len(df)} dòng")
print(f"  Cài sẵn: 7 dòng nhập trùng, {huy.sum()} đơn hủy viết 3 kiểu")
print("  Tô Văn Lực nghỉ thứ Năm, thứ Sáu tuần 50")
print("  Tuần 51 mới có dữ liệu thứ Hai đến thứ Tư")
