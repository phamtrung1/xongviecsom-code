"""Năm thao tác cơ bản với ngày tháng, chỉ dùng thư viện có sẵn của Python."""
from datetime import date, datetime, timedelta

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy",
       "Chủ nhật"]

# 1) Tạo một ngày. Mình cố định ngày thay vì date.today() để chạy lại
#    lúc nào cũng ra đúng kết quả như trong video.
nhan = date(2027, 4, 29)
print("1) Tạo ngày     :", repr(nhan))

# 2) Đọc chuỗi kiểu Việt Nam ngày/tháng/năm thành ngày thật
d = datetime.strptime("29/04/2027", "%d/%m/%Y").date()
print("2) Đọc chuỗi    : '29/04/2027' ->", repr(d), "| bằng nhau:", d == nhan)

# 3) Viết ngày ra chuỗi theo kiểu Việt Nam
print("3) Viết ra chuỗi:", d.strftime("%d/%m/%Y"), "| ISO:", d.isoformat())

# 4) Thứ trong tuần: weekday() đếm từ 0 (Thứ Hai) đến 6 (Chủ nhật)
print("4) Thứ          : weekday() =", d.weekday(), "->", THU[d.weekday()],
      "| isoweekday() =", d.isoweekday())

# 5) Cộng, trừ ngày bằng timedelta; trừ hai ngày ra số ngày
sau = d + timedelta(days=3)
print("5) Cộng 3 ngày  :", sau.strftime("%d/%m/%Y"), "->", THU[sau.weekday()])
print("   Trừ hai ngày : 30/06/2027 - 29/04/2027 =",
      (date(2027, 6, 30) - d).days, "ngày")

print("Một tuần tính từ ngày nhận:")
for i in range(7):
    x = d + timedelta(days=i)
    print(f"   {x:%d/%m/%Y}  weekday={x.weekday()}  {THU[x.weekday()]}")
