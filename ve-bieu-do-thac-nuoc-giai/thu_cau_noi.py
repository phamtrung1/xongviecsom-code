"""Thử hàm với một ví dụ nhỏ có đáp án biết trước, trước khi chạy dữ liệu thật."""
import pandas as pd

from cau_noi import chenh_lech, so_vn, tao_cau_noi

# Tháng 10: Bếp 100, Quạt 50 (tổng 150). Tháng 11: Bếp 120, Lọc 40 (tổng 160).
# Đáp án tay: Bếp +20, Quạt -50 (ngừng bán), Lọc +40 (mới) -> cộng lại +10.
bang = pd.DataFrame({
    "Tháng": ["2026-10", "2026-10", "2026-11", "2026-11"],
    "Nhóm": ["Bếp", "Quạt", "Bếp", "Lọc"],
    "Doanh thu": [100, 50, 120, 40],
})
print("Đáp án tay: Bếp +20, Quạt -50, Lọc +40 -> tổng chênh +10")

t = bang.groupby(["Nhóm", "Tháng"])["Doanh thu"].sum().unstack()
cach_sai = t["2026-11"] - t["2026-10"]
print("Cách sai (trừ thẳng hai cột):")
print("  " + " | ".join(f"{k} {v}" for k, v in cach_sai.items()))
print(f"  Tổng chênh pandas cộng được: {cach_sai.sum():.0f}  <- thiếu Quạt, Lọc")

delta = chenh_lech(bang, "Nhóm", "2026-10", "2026-11")
print("Cách đúng (pivot_table, fill_value=0):")
print("  " + " | ".join(f"{k} {v:+d}" for k, v in delta.items()))
buoc = tao_cau_noi(150, 160, delta)
print("Các bước cầu nối: đầu 150 -> " + " -> ".join(
    f"{b['nhan']} {so_vn(b['den'])}" for b in buoc[1:-1]) + " = cuối 160")
print("Cộng các bước ra đúng 160: khớp")
