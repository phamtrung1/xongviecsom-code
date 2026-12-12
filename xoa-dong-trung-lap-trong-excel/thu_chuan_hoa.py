"""Thử các hàm chuẩn hóa với vài ô khó mà mình biết sẵn đáp án."""
import unicodedata

from chuan_hoa import bo_dau, gon_dau_cach, khoa_o, khoa_sdt

print("1) Dấu cách lạ về cùng một dạng:")
for o in ["  Lê Văn Nam ", "Lê  Văn Nam", "Lê Văn Nam", "Lê Văn Nam\t"]:
    print(f"  {o!r:22} -> {gon_dau_cach(o)!r}")

print("2) Hoa thường và dấu tiếng Việt:")
for o in ["ĐẶNG THỊ HÀ", "đặng thị hà", "Đặng Thị Hà"]:
    print(f"  {o:14} -> {khoa_o('Họ tên', o, 3)}")

print("3) Số điện thoại nhiều kiểu gõ:")
for o in ["0912 345 678", "+84 912 345 678", "0912.345.678", "912345678"]:
    print(f"  {o:16} -> {khoa_sdt(o)}")

print("4) Kiểm tra cạm bẫy:")
a = unicodedata.normalize("NFC", "Hòa")
b = unicodedata.normalize("NFD", "Hòa")
print(f"  Cùng chữ Hòa, hai kiểu mã hóa: {a == b} -> sau NFC: "
      f"{a == unicodedata.normalize('NFC', b)}")
print(f"  Hòa và Hoa sau khi bỏ dấu: {bo_dau('Hòa') == bo_dau('Hoa')}")
an = "Lê Văn​Nam"
print(f"  Ký tự vô hình (zero-width) có bị gỡ không: "
      f"{gon_dau_cach(an) == 'Lê Văn Nam'}")
