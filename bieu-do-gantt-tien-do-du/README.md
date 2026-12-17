# Biểu đồ Gantt Excel từ bảng công việc: tự vẽ tiến độ dự án bằng Python

▶ Video hướng dẫn: https://youtu.be/g4IYTs2xJ2I

## Cách chạy

```bash
pip install pandas openpyxl
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl; numpy được cài kèm pandas). Dự án mở cửa hàng là dữ liệu giả lập, tạo bằng seed cố định, không phải số liệu của công ty nào. Script chỉ bỏ thứ Bảy, Chủ nhật (chưa có ngày lễ), tính lịch theo kế hoạch ban đầu và không kiểm tra một người làm hai việc cùng lúc; biểu đồ là màu tô sẵn nên đổi ngày thì phải chạy lại script. Hình trong video dựng từ chính file Excel vừa tạo, không phải ảnh chụp màn hình phần mềm Excel.

## Các file

- `kiem_tra_moi_truong.py`
- `lich.py`
- `tao_du_lieu_mau.py`
- `tao_gantt.py`
- `them_viec_loi.py`
- `thu_ham.py`
- `xem_bang_tho.py`
- `xuat_hinh_anh.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
