"""Thử hàm làm sạch trên vài chuỗi nhỏ để thấy từng ký tự bị xử lý ra sao."""
from lam_sach import lam_sach_o

ZWSP = "\N{ZERO WIDTH SPACE}"       # ký tự ẩn bề rộng bằng 0
NBSP = "\N{NO-BREAK SPACE}"         # dấu cách không ngắt dòng

MAU = [
    "  Nguyễn Văn   An ",           # cách đầu, cuối, nhiều cách giữa
    "KH0012" + ZWSP,                # mã dính ký tự ẩn
    "Số 12" + NBSP + "Lê Lợi",      # NBSP nằm giữa hai từ
    "Quận 1,\nTP. Hà Nội\n",        # xuống dòng trong ô
    "Công ty\tHòa Phát",            # dấu tab
]
for s in MAU:
    print(f"{s!r:<32}-> {lam_sach_o(s)!r}")

print()
a, b = "KH0012" + ZWSP, "KH0012"
print("Hai mã trông giống nhau:", a == b, "| độ dài", len(a), "và", len(b))
print("strip() có bỏ được không:", a.strip() == b)
print("Sau khi làm sạch:", lam_sach_o(a) == b)
