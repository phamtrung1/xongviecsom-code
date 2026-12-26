# Tách dữ liệu trong 1 ô Excel thành nhiều dòng bằng Python: mỗi mã hàng 1 dòng

▶ Video hướng dẫn: https://youtu.be/YSvSv0T0X3Y

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Dữ liệu đơn hàng, danh mục và tên khách hàng đều là dữ liệu giả lập tạo bằng seed cố định, không phải số liệu của doanh nghiệp nào. Hàm tách chấp nhận dấu phẩy, chấm phẩy và xuống dòng trong ô, và chỉ đọc số lượng là số nguyên: nếu dữ liệu của bạn có số thập phân viết bằng dấu phẩy, hoặc tách cột chứa tên hàng có dấu phẩy, hãy sửa hàm trước khi dùng.

## Các file

- `gop_nguoc.py`
- `sai_lam.py`
- `tach.py`
- `tach_dong.py`
- `tao_du_lieu.py`
- `thu_ham.py`
- `xem_o_kho.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
