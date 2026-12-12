"""Giả lập lỗi hay gặp: tháng 10 shop mở bán 2 mã mới trên trang bán hàng,
nhưng quên thêm vào file danh mục sản phẩm."""
import pandas as pd

don = pd.read_csv("du_lieu/don_hang_Q3_2026.csv", dtype=str,
                  encoding="utf-8-sig")
t10 = don[don["Ngày đặt"].str.endswith("/09/2026")].copy()
t10["Ngày đặt"] = t10["Ngày đặt"].str.replace("/09/", "/10/")
t10["Mã đơn"] = "T10-" + t10["Mã đơn"].str[2:]
moi = {"MA-061": ("Hộp đựng gạo 10kg", "219000"),
       "MA-062": ("Kệ lò vi sóng 2 tầng", "339000")}
for i, (ma, (ten, gia)) in enumerate(moi.items()):
    chon = t10.index[i::40]                  # vài dòng rải rác trong tháng
    t10.loc[chon, ["Mã SP", "Tên sản phẩm", "Đơn giá"]] = [ma, ten, gia]
t10.to_csv("du_lieu/don_hang_T10_2026.csv", index=False, encoding="utf-8-sig")
print(f"Đã tạo du_lieu/don_hang_T10_2026.csv: {len(t10):,} dòng"
      .replace(",", "."))
for ma, (ten, _) in moi.items():
    print(f"  {ma} {ten}: {(t10['Mã SP'] == ma).sum()} dòng, "
          "chưa có trong danh mục")
