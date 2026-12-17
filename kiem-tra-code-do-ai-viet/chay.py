"""Chạy hàm bao_cao() của một file code và in báo cáo.
Cách dùng: python chay.py code_ai   hoặc   python chay.py code_da_sua"""
import importlib
import sys

ten = sys.argv[1] if len(sys.argv) > 1 else "code_ai"
m = importlib.import_module(ten)


def tien(x):
    return f"{x:,.0f}".replace(",", ".")


theo_cn, theo_nv, dat = m.bao_cao()
print(f"BÁO CÁO DOANH SỐ THÁNG 11/2026 (chạy {ten}.py)")
print("Doanh số theo chi nhánh:")
for cn, so in theo_cn.items():
    print(f"  {cn!r:<14}{tien(so):>16}")
print(f"  {'Tổng':<14}{tien(theo_cn.sum()):>16}")
print(f"Đạt thưởng (từ {tien(m.NGUONG_THUONG)} đồng): {len(dat)} người")
for (ma, ho_ten), so in dat.items():
    print(f"  {ma} {ho_ten:<22}{tien(so):>16}")
