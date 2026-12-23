"""Giả lập tình huống: giữa đợt khảo sát, ai đó sửa chữ trong một câu hỏi
trên Form, nên tên cột trong file tải về không còn khớp cau_hinh.py."""
import csv

import cau_hinh as ch

CU = "Mức hài lòng với chế độ phúc lợi"
MOI = "Bạn hài lòng với chế độ phúc lợi ở mức nào?"
with open(ch.FILE_KHAO_SAT, encoding="utf-8") as f:
    dong = list(csv.reader(f))
dong[0] = [MOI if c == CU else c for c in dong[0]]
RA = "du_lieu/khao_sat_da_sua_cau_hoi.csv"
with open(RA, "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(dong)
print(f"Đã tạo {RA} ({len(dong) - 1} dòng), đổi tên một cột:")
print(f"  trước: {CU}")
print(f"  sau:   {MOI}")
