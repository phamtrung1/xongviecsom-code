# Nén file hàng loạt bằng Python: đóng gói hồ sơ từng khách hàng thành file ZIP

▶ Video hướng dẫn: https://youtu.be/S-nuykqxLc4

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl); zipfile, hashlib, re, unicodedata có sẵn trong Python. Thư viện fpdf2 và pillow chỉ dùng để tạo dữ liệu mẫu. Danh sách 12 khách hàng, tên công ty, email và toàn bộ hồ sơ là dữ liệu giả lập tạo bằng seed cố định. Mọi thiết lập (tên cột, mẫu mã khách hàng trong tên tệp, giới hạn 20 MB mỗi file ZIP, từ khóa xếp thư mục) nằm trong cau_hinh.py: hãy sửa theo cách đặt tên tệp và hệ thống email của bạn. Thư viện zipfile không tạo được ZIP có mật khẩu; nếu hồ sơ chứa thông tin nhạy cảm, hãy dùng kênh chia sẻ có kiểm soát quyền truy cập theo quy định của công ty.

## Các file

- `cau_hinh.py`
- `dong_goi.py`
- `kiem_tra_zip.py`
- `lam_hong_zip.py`
- `tao_du_lieu.py`
- `thu_nhan_dien.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
