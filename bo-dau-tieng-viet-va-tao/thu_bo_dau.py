"""Thử các hàm làm sạch với vài ô khó, trước khi chạy cả file."""
import unicodedata

from lam_sach import bo_dau, chu_cai_dau, chuan_sdt, khoa_khach, ten_gon

mau = "Đặng Thị Hương Giang"
print("Tên mẫu:", mau)

# Hai cách làm tắt hay gặp
print("encode ascii, bỏ lỗi :", mau.encode("ascii", "ignore").decode())
tach = unicodedata.normalize("NFD", mau)
quen_d = "".join(k for k in tach if unicodedata.category(k) != "Mn")
print("tách dấu, quên chữ đ :", quen_d)
print("hàm bo_dau           :", bo_dau(mau))

# Cùng một chữ, hai cách lưu
a = "Nguyễn"
b = unicodedata.normalize("NFD", a)
print(f"Nguyễn lưu 2 cách: {len(a)} và {len(b)} ký tự, bằng nhau? {a == b}")
print("Sau khi bỏ dấu, bằng nhau?", bo_dau(a) == bo_dau(b))

# Thử với toàn bộ chữ có dấu: 12 nguyên âm x 5 dấu thanh, cộng ă â ê ô ơ ư, đ
NGUYEN_AM = "aăâeêioôơuưy"
DAU = ["", "̀", "́", "̉", "̃", "̣"]
co_dau = {unicodedata.normalize("NFC", n + d) for n in NGUYEN_AM for d in DAU}
co_dau = (co_dau - set("aeiouy")) | {"đ"}
co_dau |= {k.upper() for k in co_dau}
dat = all(len(bo_dau(k)) == 1 and bo_dau(k) in "aeiouydAEIOUYD" for k in co_dau)
print(f"Chữ có dấu (thường + hoa): {len(co_dau)} chữ, bỏ dấu đều đúng? {dat}")

# Số điện thoại
for o in ["0912345678", 912345678, "0912.345.678", "+84 912 345 678",
          "091234567", None]:
    print(f"  SĐT {o!r:<18} -> {chuan_sdt(o)!r}")

# Khóa khách và chữ cái đầu
k1 = khoa_khach("  NGUYỄN  VĂN AN ", chuan_sdt(912345678))
k2 = khoa_khach("Nguyễn Văn An", chuan_sdt("0912 345 678"))
print("Hai cách gõ cùng một khóa?", k1 == k2)
print("Khóa:", k1)
print("Chữ cái đầu:", chu_cai_dau("Đặng Thị Hương Giang"),
      chu_cai_dau("Nguyễn Văn An"))

# Giới hạn: bỏ dấu làm hai tên khác nhau thành một
print("Lê Hà và Lê Hạ sau khi bỏ dấu:", ten_gon("Lê Hà"), "|",
      ten_gon("Lê Hạ"))
