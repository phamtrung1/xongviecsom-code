"""Giả lập sự cố hay gặp: file chấm công bị mở ra rồi lưu lại trên một máy
đặt định dạng ngày kiểu Mỹ, nên cột ngày giờ đổi thành tháng/ngày/năm và
mất số giây (05/10/2026 07:58:12 -> 10/5/2026 7:58)."""
import csv
from datetime import datetime

with open("du_lieu/cham_cong_T10_2026.csv", encoding="utf-8") as f:
    dong = list(csv.reader(f))
for d in dong[1:]:
    t = datetime.strptime(d[2], "%d/%m/%Y %H:%M:%S")
    d[2] = f"{t.month}/{t.day}/{t.year} {t.hour}:{t.minute:02d}"
with open("du_lieu/cham_cong_T10_luu_lai.csv", "w", newline="",
          encoding="utf-8") as f:
    csv.writer(f).writerows(dong)
print(f"Đã tạo du_lieu/cham_cong_T10_luu_lai.csv ({len(dong) - 1:,} dòng)"
      .replace(",", "."))
print("Dòng đầu:", ", ".join(dong[1]))
