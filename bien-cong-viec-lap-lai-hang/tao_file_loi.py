"""Giả lập nhật ký tháng sau do nhiều người cùng điền: có người ghi số phút
bằng chữ, có người thêm một việc mới chưa ai đánh giá."""
import csv

with open("du_lieu/nhat_ky_cong_viec.csv", encoding="utf-8") as f:
    dong = list(csv.reader(f))

dong[5][3] = "45p"                 # ghi kèm chữ "p"
dong[12][3] = "1 tiếng"            # ghi bằng chữ
dong[20][3] = ""                   # quên điền
for ngay in ["01/12/2026", "02/12/2026", "03/12/2026"]:
    dong.append([ngay, "Lan", "Xuất hóa đơn bán ra", "40", ""])

with open("du_lieu/nhat_ky_thang_sau.csv", "w", newline="",
          encoding="utf-8") as f:
    csv.writer(f).writerows(dong)
print("Đã tạo du_lieu/nhat_ky_thang_sau.csv:")
print("  3 ô Số phút ghi sai (\"45p\", \"1 tiếng\", để trống)")
print("  3 dòng việc mới 'Xuất hóa đơn bán ra' chưa có trong đặc điểm việc")
