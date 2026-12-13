# So sánh 2 file Excel bằng Python: tìm dòng thêm mới, bị xóa, bị sửa

▶ Video hướng dẫn: https://youtu.be/E59s5dEXW6E

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Bảng giá trong video là dữ liệu giả lập của một nhà cung cấp giả định, tạo bằng seed cố định. Script cần một cột khóa không trùng (ở đây là Mã hàng) và đọc cột tiền theo đơn vị đồng không có phần lẻ; hãy sửa tên cột khóa, danh sách cột cần so và cột tiền ở đầu file so_sanh.py cho khớp dữ liệu của bạn.

## Các file

- `cach_ngay_tho.py`
- `so_sanh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
