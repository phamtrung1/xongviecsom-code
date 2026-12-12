"""Ghép khi đã chuẩn hóa mã nhưng quên kiểm tra dòng trùng."""
import pandas as pd

from chuan_hoa import chuan_ma, doc_bang_ke

don = pd.read_excel("don_hang.xlsx")
don["Mã chuẩn"] = don["Mã đơn"].map(chuan_ma)
ke = doc_bang_ke("doi_soat_dvvc_a.csv")
print(f"Đơn: {len(don)} dòng, bảng kê: {len(ke)} dòng. Ghép một đối một...")
don.merge(ke, on="Mã chuẩn", how="outer", validate="one_to_one")
print("Ghép xong")
