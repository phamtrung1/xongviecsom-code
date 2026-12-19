# Tính giờ làm thêm theo tuần, tháng bằng Python: tự cảnh báo ai vượt mức

▶ Video hướng dẫn: https://youtu.be/h07vIPkg9pU

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Mọi mức trần (ngày, tuần, tháng, năm), ngưỡng “sắp chạm”, ngày làm việc, ngày lễ và tên cột nằm trong file cau_hinh.py và chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo nội quy lao động và cách tính bộ phận nhân sự của bạn đang áp dụng. Mức trần tuần là quy định nội bộ giả định; khi áp dụng giới hạn giờ làm thêm, hãy đối chiếu Bộ luật Lao động 2019 và các văn bản hướng dẫn đang có hiệu lực. Script chỉ tính số giờ, không tính tiền lương làm thêm.

## Các file

- `cau_hinh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `tinh_gio_lam_them.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
