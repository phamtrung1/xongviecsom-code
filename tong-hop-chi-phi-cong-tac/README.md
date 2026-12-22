# Tổng hợp công tác phí từ nhiều phiếu thành bảng thanh toán bằng Python

▶ Video hướng dẫn: https://youtu.be/8uNQobJakhs

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Mọi quy định (mức phụ cấp, ngưỡng chứng từ, trần khách sạn, danh sách mục của phiếu, tên loại chi phí) nằm trong file quy_dinh.py và chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo quy chế chi tiêu và văn bản đang có hiệu lực mà đơn vị của bạn áp dụng. Script không kiểm tra hóa đơn có hợp lệ hay không, không xét thuế, và không thay người duyệt: các khoản chờ xác nhận vẫn cần người quyết định.

## Các file

- `quy_dinh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `tong_hop.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
