"""Giả lập lỗi hay gặp: file đơn có mã SKU chưa nằm trong danh mục giá vốn
(sản phẩm mới lên kệ, hoặc mã gõ thiếu số 0)."""
import pandas as pd

dong = pd.read_csv("du_lieu/don_hang_T11_2026.csv", dtype=str,
                   encoding="utf-8-sig")
moi = dong.tail(5).copy()
moi["Mã đơn hàng"] = [f"DH11{i:04d}" for i in range(641, 646)]
moi["Mã SKU"] = ["MOC-13", "MOC-13", "MOC-13", "MOC-5", "MOC-5"]
moi["Tên sản phẩm"] = ["Khay gỗ decor"] * 3 + ["Khay tre 2 tầng"] * 2
moi["Đơn giá"] = ["119.000"] * 3 + ["249.000"] * 2
ra = pd.concat([dong, moi], ignore_index=True)
ra.to_csv("du_lieu/don_hang_T11_co_sku_moi.csv", index=False,
          encoding="utf-8-sig")
print(f"Thêm {len(moi)} dòng: 3 dòng MOC-13 (sản phẩm mới chưa nhập giá vốn),")
print("  2 dòng MOC-5 (gõ thiếu số 0, đúng ra là MOC-05)")
print(f"Đã ghi du_lieu/don_hang_T11_co_sku_moi.csv: {len(ra)} dòng")
