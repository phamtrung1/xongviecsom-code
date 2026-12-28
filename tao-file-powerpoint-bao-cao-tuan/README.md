# Tạo PowerPoint tự động từ Excel bằng Python: báo cáo tuần có biểu đồ và bảng

▶ Video hướng dẫn: https://youtu.be/_KUUmAezkEU

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1, openpyxl 3.1.5 và Pillow 13.0.0 (pip install pandas openpyxl pillow). Dữ liệu là đơn hàng của một cửa hàng đồ gia dụng giả định, tạo bằng seed cố định, không phải số liệu của công ty nào. Phần ghi file pptx là module tự viết, chỉ vừa đủ cho báo cáo này (chữ, bảng, hình): biểu đồ là ảnh PNG chứ không phải biểu đồ gốc của PowerPoint, và script chỉ kiểm tra cấu trúc file cùng số liệu, chưa thể thay việc mở file bằng PowerPoint để xem bằng mắt. Số tuần tính theo chuẩn ISO trong năm nên file kéo dài qua nhiều năm cần chỉnh lại. Nếu cần biểu đồ gốc, hãy xem thư viện python-pptx trong phần nguồn.

## Các file

- `bieu_do.py`
- `ghi_pptx.py`
- `kiem_tra_moi_truong.py`
- `kiem_tra_pptx.py`
- `tao_bao_cao.py`
- `tao_du_lieu.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
