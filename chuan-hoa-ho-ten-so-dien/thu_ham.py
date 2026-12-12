"""Thử từng hàm trên vài ô khó, trước khi chạy cả danh sách."""
import unicodedata as ud

from chuan_hoa import chuan_dia_chi, chuan_sdt, chuan_ten, tach_ho_ten

print("1) Vì sao không dùng thẳng .title() của Python?")
nfd = ud.normalize("NFD", "nguyễn thị ánh")
print(f"   gõ dựng sẵn: {'nguyễn thị ánh'.title()!r:<22}"
      f"tổ hợp: {nfd.title()!r}")
print(f"   'Hòa' == 'Hoà' ? {'Hòa' == 'Hoà'}   "
      f"'Thủy' == 'Thuỷ' ? {'Thủy' == 'Thuỷ'}")

print("2) Họ tên")
for o in ["  NGUYỄN   văn hoà ", nfd, "C. trần thị THUỶ", "tôn nữ minh thư",
          "Lê Văn Nam 2", "Hùng"]:
    ten, xh, ly_do, cb = chuan_ten(o)
    ho, dem, t = tach_ho_ten(ten)
    print(f"   {o!r:<22}-> {ten:<17} họ={ho}, tên={t}")
    if xh or cb:
        print(f"   {'':<22}   xưng hô={xh or '-'}  cảnh báo={cb or '-'}")

print("3) Số điện thoại")
for o in ["0912.345.678", "+84 912 345 678", 912345678, "01689 123 456",
          "0912345678 / 0383 111 222", "(028) 3822 1234", "091234567",
          "08 3829 1234"]:
    so, phu, loai, ly_do, cb = chuan_sdt(o)
    them = f" + {phu}" if phu else ""
    print(f"   {str(o):<26}-> {so or '(trống)':<11}{them} {loai}")

print("4) Địa chỉ")
for o in ["12 lê lợi,p.bến nghé , q.1,tp.hcm", "45 Xuân Thuỷ, P. Dịch Vọng, HN",
          "8 Bạch Đằng, Phường Hải Châu, DN"]:
    dc, tinh, ly_do, cb = chuan_dia_chi(o)
    print(f"   {o}\n   -> {dc}")
    print(f"      tỉnh/thành: {tinh or '(để trống)'}")
    if cb:
        print(f"      cảnh báo: {cb[0]}")
