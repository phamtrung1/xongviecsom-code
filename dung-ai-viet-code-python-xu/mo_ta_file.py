"""Mô tả cấu trúc một file Excel để dán vào đề bài gửi trợ lý AI.
Chỉ in tên sheet, dòng tiêu đề, kiểu dữ liệu từng cột và 1 ví dụ;
cột có thông tin cá nhân thì ẩn ví dụ. Không gửi nguyên file đi."""
import sys
from collections import Counter
from datetime import datetime

from openpyxl import load_workbook

FILE = sys.argv[1] if len(sys.argv) > 1 else "doanh_so_T11_2026.xlsx"
AN_VI_DU = {"Nhân viên"}                    # cột không đưa ví dụ ra ngoài


def kieu(v):
    if v is None:
        return "trống"
    if isinstance(v, datetime):
        return "ô ngày"
    if isinstance(v, (int, float)):
        return "ô số"
    s = str(v).strip()
    if s.replace(".", "").isdigit():
        return "chữ trông như số"
    if s.count("/") == 2:
        return "chữ trông như ngày"
    return "chữ"


wb = load_workbook(FILE)
dong = [f"File: {FILE}", f"Các sheet theo thứ tự: {wb.sheetnames}"]
for ws in wb.worksheets:
    rows = list(ws.iter_rows(values_only=True))
    # dòng tiêu đề: dòng đầu tiên có từ 5 ô chữ trở lên
    hd = next((i for i, r in enumerate(rows)
               if sum(isinstance(v, str) for v in r) >= 5), None)
    if hd is None:
        dong.append(f"- Sheet '{ws.title}': {len(rows)} dòng, không phải bảng")
        continue
    cuoi = rows[-1]
    than = rows[hd + 1:]
    if isinstance(cuoi[0], str) and not str(cuoi[0]).isdigit():
        than = than[:-1]
        dong.append(f"- Sheet '{ws.title}': tiêu đề cột ở dòng {hd + 1}, "
                    f"{len(than)} dòng dữ liệu")
        dong.append(f"  Dòng cuối (dòng {len(rows)}) là '{cuoi[0]}', "
                    "không phải dữ liệu")
    else:
        dong.append(f"- Sheet '{ws.title}': tiêu đề cột ở dòng {hd + 1}, "
                    f"{len(than)} dòng dữ liệu")
    for j, ten in enumerate(rows[hd]):
        cot = [r[j] for r in than]
        dem = Counter(kieu(v) for v in cot)
        mo_ta = ", ".join(f"{k} {n}" for k, n in dem.most_common())
        vd = next((v for v in cot if v is not None), "")
        if isinstance(vd, datetime):
            vd = vd.strftime("%d/%m/%Y")
        vd = "(ẩn)" if ten in AN_VI_DU else repr(vd)
        dong.append(f"  {ten:<11}{mo_ta}; ví dụ {vd}"[:80])

open("mo_ta_file.txt", "w", encoding="utf-8").write("\n".join(dong) + "\n")
print("\n".join(dong))
print("Đã ghi mo_ta_file.txt: dán phần này vào đề bài, không cần gửi file.")
