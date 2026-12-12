"""Hàm đầu tiên: nhận một ô tiền dạng chữ, trả về số."""


def tien_don_gian(o):
    s = o.replace(" đ", "").replace(".", "")
    return int(s)


print(tien_don_gian("12.500.000 đ"))
print(tien_don_gian("12.500.000 đ") + tien_don_gian("1.250.000 đ"))
try:
    tien_don_gian("chưa có")
except ValueError as loi:
    print("ValueError:", loi)
