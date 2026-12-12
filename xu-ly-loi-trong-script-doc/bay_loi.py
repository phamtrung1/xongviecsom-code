"""Chạy 10 đoạn code sai thường gặp, ghi lại đúng dòng cuối Python in ra,
kèm nghĩa tiếng Việt. Xuất bang_loi.csv và bang_tra_loi.html."""
import csv
import html
import platform
import textwrap
import traceback

from doc_loi import tra_nghia

VI_DU = [
    "if tong > 0\n    print(tong)",
    "for so in [1, 2]:\nprint(so)",
    "tong_tien = 0\nprint(tong_tein)",
    "ten = 'Kế toán'\nten.append('A')",
    "print('Tổng: ' + 1250000)",
    "so_tien = int('1.250.000')",
    "dong = {'Thành tiền': '250.000'}\ndong['Số tiền']",
    "so_ngay = 0\nbinh_quan = 1250000 / so_ngay",
    "open('du_lieu/bao_cao_T13.csv')",
    "import openpyxll",
]

print(f"Python {platform.python_version()}: 10 lỗi hay gặp")
bang = []
for so, code in enumerate(VI_DU, 1):
    try:
        exec(compile(code, "vi_du.py", "exec"), {})
    except Exception as loi:
        cuoi = traceback.format_exception_only(loi)[-1].strip()
        nghia, goi_y = tra_nghia(loi)
        bang.append([type(loi).__name__, cuoi.split(": ", 1)[-1], nghia,
                     goi_y, code.replace("\n", " ⏎ ")])
        for i, doan in enumerate(textwrap.wrap(cuoi, 72)):
            print(f"{so:>2}. {doan}" if i == 0 else f"      {doan}")
        print(f"    → {nghia}")

with open("bang_loi.csv", "w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows([["Tên lỗi", "Python nói", "Nghĩa là"]]
                            + [r[:3] for r in bang])

dong = "".join(
    "<tr>" + "".join(f"<td>{html.escape(o)}</td>" for o in (r[0], r[4], r[2], r[3]))
    + "</tr>" for r in bang)
open("bang_tra_loi.html", "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="vi"><meta charset="utf-8"><style>
body{{margin:0;width:1600px;height:900px;overflow:hidden;background:#fff;
font-family:Arial,Helvetica,sans-serif;color:#1d2b26}}
h1{{font-size:32px;margin:20px 28px 4px}} p{{font-size:20px;margin:0 28px 14px;
color:#55655f}} table{{border-collapse:collapse;margin:0 28px;width:1544px}}
th{{background:#1F6F54;color:#fff;font-size:21px;padding:8px;text-align:left}}
td{{font-size:21px;padding:8px 10px;border-bottom:1px solid #d9e2dd}}
td:first-child{{font-family:Menlo,Consolas,monospace;font-weight:bold;
color:#b3261e}} td:nth-child(2){{font-family:Menlo,Consolas,monospace;
font-size:18px}} tr:nth-child(even) td{{background:#f4f8f6}}</style>
<h1>Bảng tra: 10 lỗi Python hay gặp (dòng cuối của Traceback)</h1>
<p>Kết quả chạy thật bay_loi.py · Python {platform.python_version()} ·
⏎ là xuống dòng</p><table><tr><th>Tên lỗi</th><th>Đoạn code gây lỗi</th>
<th>Nghĩa là</th><th>Nên làm</th></tr>{dong}</table>""")
print("Đã xuất: bang_loi.csv, bang_tra_loi.html")
