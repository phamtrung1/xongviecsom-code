"""Tạo file thử lỗi: lấy 120 dòng đầu của file nguồn rồi xóa 3 ô chi nhánh."""
import pandas as pd

df = pd.read_excel("don_hang_thang_10.xlsx").head(120)
cac_dong = [17, 58, 96]
df.loc[cac_dong, "Chi nhánh"] = None
df.to_excel("don_hang_thang_11.xlsx", index=False)
print(f"Đã tạo don_hang_thang_11.xlsx: {len(df)} dòng (file thử lỗi)")
print(f"Đã xóa {len(cac_dong)} ô Chi nhánh, ở dòng Excel số "
      + ", ".join(str(i + 2) for i in cac_dong))
