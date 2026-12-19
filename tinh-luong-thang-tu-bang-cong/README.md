# Tính lương Excel từ bảng công bằng Python: lương ngày công, phụ cấp, khấu trừ

▶ Video hướng dẫn: https://youtu.be/Qg2Ecns80xI

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Mọi quy định tính lương (công chuẩn, phụ cấp ăn trưa, điều kiện chuyên cần, tỷ lệ trích bảo hiểm) nằm trong file quy_dinh.py và chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo quy chế lương của công ty bạn và để kế toán đối chiếu tỷ lệ, mức lương đóng, mức trần bảo hiểm theo quy định đang có hiệu lực. Script chưa tính thuế thu nhập cá nhân và tiền tăng ca. Bảng lương là dữ liệu cá nhân: đừng dán dữ liệu thật vào công cụ trực tuyến.

## Các file

- `gop_ngay_tho.py`
- `quy_dinh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `tinh_luong.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
