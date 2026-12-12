"""Bảng ca thử cho hàm đổi ô tiền thành số. Chạy lại sau mỗi lần sửa hàm."""
import csv

from cong_cu_excel import tien_tu_chu

CA = [
    ("12.500.000 đ", 12500000),
    ("3.400.000 VNĐ", 3400000),
    ("0 đ", 0),
    ("", None),
    ("N/A", None),
    ("1,250,000", None),
    ("-500.000", None),
    ("1.250.000", 1250000),
    ("  800.000 đ  ", 800000),
    ("5.000.000 vnd", 5000000),
    ("chưa có", None),
]

dong, dat = [], 0
for o, mong_doi in CA:
    ra = tien_tu_chu(o)
    ok = ra == mong_doi
    dat += ok
    dong.append([repr(o), repr(mong_doi), repr(ra), "đạt" if ok else "SAI"])
    if not ok:
        print(f"SAI: {o!r} mong đợi {mong_doi!r}, nhận {ra!r}")

with open("ca_kiem_thu.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Ô trong file", "Mong đợi", "Hàm trả về", "Kết quả"])
    w.writerows(dong)

print(f"Đạt {dat}/{len(CA)} ca")
print("Giới hạn đã biết: kiểu Mỹ và số âm bị coi là không đọc được")
