# Tính công máy chấm công bằng Python: đi muộn, quên chấm, tăng ca ra Excel

▶ Video hướng dẫn: https://youtu.be/Mw7RQES5HW8

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Mọi quy định tính công (giờ vào ca, số phút cho phép trễ, cách tính và làm tròn tăng ca) nằm trong file quy_dinh.py và chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo nội quy lao động, thỏa thuận và cách tính mà bộ phận nhân sự, kế toán của bạn đang áp dụng. Script chỉ tính số giờ, không tính tiền lương; khi áp dụng hệ số lương làm thêm giờ hay giới hạn giờ làm thêm, hãy đối chiếu văn bản pháp luật đang có hiệu lực.

## Các file

- `quy_dinh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `tinh_cong.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
