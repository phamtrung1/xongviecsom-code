# Sắp xếp file tự động bằng Python: dọn thư mục Downloads theo loại file và tháng

▶ Video hướng dẫn: https://youtu.be/SasRjc1L5fY

## Cách chạy

```bash
pip install pandas openpyxl
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12 và chỉ dùng thư viện chuẩn (pathlib, shutil, hashlib, csv, datetime), không cần pip install. Thư mục Downloads_mau trong video gồm file giả lập tạo bằng seed cố định; nội dung mỗi file chỉ là vài nghìn byte ngẫu nhiên, không phải tài liệu thật. Script mặc định chỉ XEM TRƯỚC, không xóa file nào, không ghi đè file nào và ghi nhật ký để hoàn tác; dù vậy, hãy chạy thử trên một bản sao vài chục file trước khi dùng cho thư mục thật của bạn.

## Các file

- `cau_hinh.py`
- `doi_chieu.py`
- `hoan_tac.py`
- `sap_xep.py`
- `tai_them.py`
- `tao_thu_muc_mau.py`
- `tao_xung_dot.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
