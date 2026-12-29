# Biểu đồ waterfall doanh thu: giải thích tăng giảm so với tháng trước bằng Python

▶ Video hướng dẫn: https://youtu.be/4J5hzg3EzPc

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Dữ liệu đơn hàng là dữ liệu giả lập, tạo bằng seed cố định, không phải số liệu của công ty nào. Script chỉ so đúng hai tháng, cần mức lũy kế luôn dương, và chưa tách ảnh hưởng của giá với số lượng. Biểu đồ trong file Excel mới được kiểm tra bằng cách đọc lại file bằng openpyxl, hãy mở file trong Excel để xem lại trước khi gửi.

## Các file

- `cau_noi.py`
- `kiem_tra_moi_truong.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `thu_cau_noi.py`
- `ve_hinh.py`
- `ve_thac_nuoc.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
