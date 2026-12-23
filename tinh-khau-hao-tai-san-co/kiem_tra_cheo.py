"""Soát chéo: đọc lại file Excel vừa tạo và kiểm tra bằng các phép tính độc lập."""
import pandas as pd

import quy_dinh as qd

FILE = f"khau_hao_{qd.NAM}.xlsx"
kq = pd.read_excel(FILE, sheet_name="Khấu hao")
nhom = pd.read_excel(FILE, sheet_name="Theo nhóm")
print(f"Đọc lại {FILE}: {len(kq)} tài sản, {len(nhom)} nhóm")
col = f"Khấu hao {qd.NAM}"
thang = [f"T{i}" for i in range(1, 13)]
ket_qua = []

l1 = (kq[thang].sum(axis=1) != kq[col]).sum()
ket_qua.append(("Tổng 12 tháng = khấu hao năm", l1))

l2 = (kq["Hao mòn đầu năm"] + kq[col] != kq["Hao mòn cuối năm"]).sum()
ket_qua.append(("Đầu năm + trong năm = cuối năm", l2))

l3 = (kq["Nguyên giá"] - kq["Hao mòn cuối năm"] != kq["Giá trị còn lại"]).sum()
l3 += (kq["Giá trị còn lại"] < 0).sum()
ket_qua.append(("Nguyên giá - hao mòn = còn lại, không âm", l3))

het = kq[kq["Trạng thái"].isin(["Hết khấu hao", "Đã hết từ trước"])]
l4 = (het["Hao mòn cuối năm"] != het["Nguyên giá"]).sum()
ket_qua.append((f"Hết khấu hao: hao mòn = nguyên giá ({len(het)} TS)", l4))

# Tháng dùng trọn vẹn: so với công thức SLN của Excel, SLN(giá; 0; năm) / 12
du = kq[kq["Trạng thái"] == "Đang khấu hao"]
sln = du["Nguyên giá"] / du["Số năm"] / 12
l5 = ((du["T6"] - sln).abs() > 1).sum()
ket_qua.append((f"Tháng 6 so với SLN/12, sai số ≤ 1 đồng ({len(du)} TS)", l5))

l6 = nhom[col].sum() - kq[col].sum()
ket_qua.append(("Tổng theo nhóm = tổng theo tài sản", abs(l6)))

for i, (ten, lech) in enumerate(ket_qua, 1):
    print(f"{i}) {ten}: lệch {lech}")
if any(lech for _, lech in ket_qua):
    raise SystemExit("Soát chéo KHÔNG đạt")
print(f"Soát chéo đạt: {len(ket_qua)}/{len(ket_qua)} phép kiểm tra.")
