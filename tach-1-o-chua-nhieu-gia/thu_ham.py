"""Thử các hàm tách với những ô khó, trước khi chạy trên cả file."""
from tach import hien, tach_ma, tach_o, tach_so_luong

print("Thử hàm tách mã hàng:")
for o in ["BD-101, DY-202, CT-301", "BD-101,DY-202", "BD-101; DY-202",
          "BD-101\nDY-202", "BD-101, DY-202, ", "bd-101, dy-202",
          " BD-101 ,, DY- 202 ", "BD-1O1, DY-202"]:
    print(f"  {hien(o):<24} -> {tach_ma(o)}")

print("Thử hàm tách số lượng:")
for o in ["2, 5, 10", 12, 12.0, "3; hai", "1,5"]:
    print(f"  {hien(o):<24} -> {tach_so_luong(o)}")

print("Vì sao chỉ tách cột MÃ, không tách cột TÊN hàng:")
o = "Dây đơn 1,5mm, Công tắc đơn"
print(f"  {hien(o)}")
print(f"  -> {tach_o(o)}")
print(f"  Đúng ra là 2 món, nhưng bị tách thành {len(tach_o(o))} phần.")
