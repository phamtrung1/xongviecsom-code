"""Những ca dễ gây lỗi khi chia tiền: hàm phải trả kết quả hợp lý hoặc
từ chối kèm lý do rõ ràng."""
from phan_bo import chia_chinh_xac, vn

CA = [
    ("Ba dòng bằng nhau", 1_000_000, [1, 1, 1], 1),
    ("Tổng nhỏ hơn số dòng", 2, [5, 5, 5], 1),
    ("Một dòng có trọng số 0", 900_000, [30, 0, 60], 1),
    ("Diện tích có số lẻ", 1_000_000, [120.5, 99.5, 80], 1),
    ("Chia theo bội số 1.000", 10_000_000, [1, 1, 1], 1000),
    ("Tổng có phần lẻ", 1_234_567.5, [1, 2], 1),
    ("Có trọng số âm", 1_000_000, [3, -1], 1),
    ("Trọng số là chữ", 1_000_000, [3, "120 m2"], 1),
    ("Toàn trọng số 0", 1_000_000, [0, 0], 1),
    ("Danh sách rỗng", 1_000_000, [], 1),
    ("Tổng không chia hết", 10_000_500, [1, 1, 1], 1000),
]
for ten, tong, w, dv in CA:
    try:
        kq = chia_chinh_xac(tong, w, dv)
        print(f"{ten}:")
        print("  " + " + ".join(vn(x) for x in kq) + f" = {vn(sum(kq))}")
    except ValueError as loi:
        print(f"{ten}:")
        print(f"  TỪ CHỐI: {loi}")
