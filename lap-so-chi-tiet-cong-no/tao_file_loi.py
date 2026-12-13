"""Giả lập file giao dịch bị sửa tay: hai ô số tiền gõ sai định dạng."""
import pandas as pd

g = pd.read_csv("du_lieu/giao_dich_T11_2026.csv", dtype=str,
                encoding="utf-8-sig", keep_default_na=False)
g.loc[6, "Số tiền"] = "12,5tr"
g.loc[40, "Số tiền"] = "8.500.000đ"
g.to_csv("du_lieu/giao_dich_T11_loi.csv", index=False, encoding="utf-8-sig")
print("Đã tạo du_lieu/giao_dich_T11_loi.csv (bản sửa tay, có 2 ô sai)")
for i in (6, 40):
    r = g.loc[i]
    print(f"  dòng {i + 2}: {r['Số chứng từ']} {r['Mã KH']} "
          f"số tiền '{r['Số tiền']}'")
