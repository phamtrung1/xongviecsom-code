"""Cách ngây thơ: gộp mọi file trong thư mục theo thứ tự tên file.

Script này chỉ IN RA thứ tự sẽ gộp, để thấy vì sao không nên làm vậy.
"""
from pathlib import Path

import pandas as pd

THU_MUC = Path("du_lieu/de_nghi_thanh_toan")

theo_ten = sorted(p.name for p in THU_MUC.glob("*.pdf"))
bang_ke = pd.read_excel("du_lieu/bang_ke_T11.xlsx").sort_values("STT")
dung = list(bang_ke["Tên file"])

print(f"Gộp theo tên file: {len(theo_ten)} file (bảng kê chỉ có {len(dung)})")
print(f"  {'Vị trí':<7} {'Theo tên file':<29} {'Theo bảng kê'}")
for i in range(max(len(theo_ten), len(dung))):
    a = theo_ten[i] if i < len(theo_ten) else "-"
    b = dung[i] if i < len(dung) else "-"
    dau = "  " if a == b else "≠ "
    print(f"{dau}{i + 1:<7} {a:<29} {b}")
lech = sum(1 for a, b in zip(theo_ten, dung) if a != b)
print(f"Lệch thứ tự: {lech}/{len(dung)} vị trí đầu,"
      f" thừa {len(theo_ten) - len(dung)} file")
