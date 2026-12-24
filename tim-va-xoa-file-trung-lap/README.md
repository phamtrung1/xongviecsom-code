# Tìm file trùng lặp trên máy tính bằng Python: so sánh nội dung, xóa an toàn

▶ Video hướng dẫn: https://youtu.be/wYsZHd4dBeE

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12 (cần Python 3.11 trở lên vì dùng hashlib.file_digest); script tìm trùng và khôi phục chỉ dùng thư viện chuẩn, không cần pip install. Thư viện openpyxl chỉ dùng trong file tạo dữ liệu mẫu. Ổ chung trong video là dữ liệu giả lập tạo bằng seed cố định; nội dung mỗi file chỉ là byte ngẫu nhiên, không phải tài liệu thật. Script mặc định chỉ XEM TRƯỚC, không bao giờ xóa hẳn file nào, chỉ chuyển file thừa vào thư mục _Cho_xoa và ghi nhật ký để khôi phục; dù vậy, hãy chạy thử trên một bản sao vài trăm file trước khi dùng cho ổ thật của bạn.

## Các file

- `cau_hinh.py`
- `doi_chieu.py`
- `dong_nghiep_sua.py`
- `khoi_phuc.py`
- `so_sanh_thu.py`
- `tao_du_lieu.py`
- `tim_trung.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
