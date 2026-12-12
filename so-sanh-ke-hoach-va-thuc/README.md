# Ngân sách kế hoạch thực hiện: so sánh theo phòng ban, tô màu vượt chi bằng Python

▶ Video hướng dẫn: https://youtu.be/-T0v8dkl-yo

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Kỳ so sánh, hai ngưỡng tô màu, bảng tên phòng ban viết khác và tên cột nằm trong file quy_dinh.py; tất cả chỉ là VÍ DỤ của một công ty giả định, hãy sửa theo quy chế quản lý ngân sách của bạn. Script chỉ so sánh số đã ghi trong sổ chi với kế hoạch trong file, không thay thế việc duyệt chi hay giải trình. Phần trăm trong file Excel là số do script ghi, không phải công thức: sửa số liệu bằng tay thì phải chạy lại script.

## Các file

- `dinh_dang.py`
- `quy_dinh.py`
- `so_sanh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
