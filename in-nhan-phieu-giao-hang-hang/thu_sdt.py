"""Thử hàm chuẩn hóa SĐT với những kiểu ghi hay gặp trong file đơn."""
import csv

from gop_don import chuan_hoa_sdt

THU = ["0987654321", 987654321, "987654321.0", "+84 987 654 321",
       "0987.654.321", "84987654321", "098765432", "024 3826 1234", ""]

dong = []
for gia_tri in THU:
    try:
        so, cach = chuan_hoa_sdt(gia_tri)
        ket_qua = f"{so}  ({cach})"
    except ValueError as e:
        ket_qua = f"TỪ CHỐI: {e}"
    dong.append([repr(gia_tri), ket_qua])
    print(f"{repr(gia_tri):<18} -> {ket_qua}")

with open("thu_sdt.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([["Trong ô Excel", "Sau khi chuẩn hóa"], *dong])
