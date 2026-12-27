"""Chạy thử bản viết nhanh trên file GIẢ, in lỗi gọn thay vì cả traceback."""
import runpy
import sys
import traceback

import pandas as pd

FILE = "du_lieu_gia/nhan_su_GIA.xlsx"
sys.argv = ["tinh_luong_ban_dau.py", FILE]
try:
    runpy.run_path("tinh_luong_ban_dau.py", run_name="__main__")
except Exception as loi:
    dong = [f for f in traceback.extract_tb(loi.__traceback__)
            if f.filename.endswith("tinh_luong_ban_dau.py")][-1]
    print(f"Bản viết nhanh DỪNG ở dòng {dong.lineno}:")
    print(f"  {dong.line}")
    print(f"  {type(loi).__name__}: {loi}")
    df = pd.read_excel(FILE)
    chu = df[df["Lương cơ bản"].map(lambda v: isinstance(v, str))]
    print(f"  Nguyên nhân: {len(chu)} ô 'Lương cơ bản' là chữ, ví dụ "
          f"{chu['Lương cơ bản'].iloc[0]!r} (dòng {chu.index[0] + 2})")
    # Lỗi thứ hai nằm ngay sau: giả sử chỉ sửa ô chữ, còn ô phụ cấp trống
    luong = df["Lương cơ bản"].map(lambda v: int(str(v).replace(".", "")))
    sai = (luong + df["Phụ cấp"]).sum()             # trống + số = trống
    dung = (luong + df["Phụ cấp"].fillna(0)).sum()
    so = lambda x: f"{int(x):,}".replace(",", ".")
    print(f"  Lỗi ẩn phía sau: {df['Phụ cấp'].isna().sum()} ô 'Phụ cấp' trống")
    print(f"    tổng tính ra {so(sai)} đồng, đúng ra {so(dung)} đồng")
    print(f"    thiếu {so(dung - sai)} đồng mà không báo lỗi gì")
    sys.exit(1)
