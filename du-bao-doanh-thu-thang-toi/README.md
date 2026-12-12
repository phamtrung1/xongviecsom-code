# Dự báo doanh thu tháng tới bằng trung bình trượt: cách làm và giới hạn thật

▶ Video hướng dẫn: https://youtu.be/tMIPevPUU8o

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Dữ liệu doanh thu là dữ liệu giả lập của một cửa hàng giả định, không phải số liệu thật. Mọi thiết lập (tên cột, định dạng tháng, số tháng lấy trung bình) nằm trong file cau_hinh.py: hãy sửa cho khớp file của bạn. Trung bình trượt là cách dự báo rất đơn giản, không thấy mùa vụ và chậm khi doanh thu đổi hướng; sai số và khoảng tham khảo trong video chỉ đúng với dữ liệu mẫu, nên hãy tự chạy lại quá khứ trên dữ liệu của bạn trước khi dựa vào con số dự báo để ra quyết định.

## Các file

- `cau_hinh.py`
- `du_bao.py`
- `gioi_han.py`
- `ham_du_bao.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `tien_ich.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
