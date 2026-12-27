"""Mở lại file Excel, kiểm tra mọi liên kết nội bộ có trỏ tới sheet còn tồn tại."""
import sys

from openpyxl import load_workbook

from lien_ket import tach_dia_chi

duong_dan = sys.argv[1] if len(sys.argv) > 1 else "bao_cao_quy_3.xlsx"
wb = load_workbook(duong_dan)
dung, hong = 0, []
for ws in wb.worksheets:
    for dong in ws.iter_rows():
        for o in dong:
            if not o.hyperlink:
                continue
            dich = tach_dia_chi(o.hyperlink.location)
            if dich and dich[0] in wb.sheetnames:
                dung += 1
            else:
                hong.append(f"{ws.title}!{o.coordinate} -> {o.hyperlink.location}")
print(f"Kiểm tra {duong_dan}: {dung + len(hong)} liên kết")
print(f"  đúng: {dung} · hỏng: {len(hong)}")
for h in hong:
    print("  HỎNG:", h)
sys.exit(1 if hong else 0)
