"""Thử cách làm tay quen thuộc: sao chép file tháng trước, dán số tháng mới
vào bảng, biểu đồ vẫn giữ vùng dữ liệu cũ. Đếm xem biểu đồ bỏ sót gì."""
import pandas as pd

THANG_TRUOC = "bao_cao/Bao_cao_ban_hang_2026-10.xlsx"
THANG_NAY = "bao_cao/Bao_cao_ban_hang_2026-11.xlsx"
T = "T11/2026"


def so(x):
    return f"{x:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".")


cu = pd.read_excel(THANG_TRUOC, sheet_name="Nhân viên")
moi = pd.read_excel(THANG_NAY, sheet_name="Nhân viên")
cuoi = len(cu) + 1                              # dòng cuối vùng cũ
print(f"File tháng 10: {len(cu)} nhân viên, biểu đồ lấy vùng B2:B{cuoi}")
print(f"Dán số tháng 11 vào: bảng có {len(moi)} nhân viên")
tren, sot = moi.head(len(cu)), moi.iloc[len(cu):]
print(f"Giữ vùng cũ B2:B{cuoi}: biểu đồ chỉ hiện {len(tren)}/{len(moi)} người")
for _, r in sot.iterrows():
    print(f"  Không có trên biểu đồ: {r['Nhân viên']}, "
          f"{so(r[T])} triệu đồng, {r['Số đơn']} đơn")
print(f"  Biểu đồ cộng được {so(tren[T].sum())} / {so(moi[T].sum())} "
      "triệu đồng")
print(f"Script tính vùng theo số dòng thật: B2:B{len(moi) + 1}, "
      f"đủ {len(moi)}/{len(moi)} người")
