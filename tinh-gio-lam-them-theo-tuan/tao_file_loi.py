"""Giả lập file do từng người tự gõ giờ làm thêm: mỗi người một kiểu."""
import pandas as pd

GOC = "du_lieu/lam_them_26-10_30-11.csv"
bang = pd.read_csv(GOC, dtype=str, encoding="utf-8-sig")
sua = {40: ("Đến giờ", "19h30"), 85: ("Đến giờ", "19.00"),
       120: ("Từ giờ", "5:30 PM"), 160: ("Đến giờ", "")}
for i, (cot, gia_tri) in sua.items():
    print(f"dòng {i + 2}: {cot} '{bang.at[i, cot]}' -> '{gia_tri}'")
    bang.at[i, cot] = gia_tri
bang.to_csv("du_lieu/lam_them_tu_go.csv", index=False, encoding="utf-8-sig")
print("Đã ghi du_lieu/lam_them_tu_go.csv (4 ô giờ bị gõ sai kiểu)")
