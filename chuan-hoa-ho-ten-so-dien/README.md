# Chuẩn hóa dữ liệu khách hàng bằng Python: họ tên, số điện thoại, địa chỉ

▶ Video hướng dẫn: https://youtu.be/Wpkt9wHEUIk

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl); phần xử lý chữ chỉ dùng thư viện chuẩn unicodedata và re. Tên người, số điện thoại và địa chỉ đều là dữ liệu giả lập ghép ngẫu nhiên, không phải của ai. Mọi quy tắc (kiểu đặt dấu, từ xưng hô, họ kép, đầu số di động và cố định, bảng đổi đầu số 11 số cũ, bảng tên tỉnh thành, mẫu viết tắt) nằm trong quy_tac.py: hãy đối chiếu bảng đầu số với thông báo chính thức của nhà mạng trước khi dùng. Script chỉ chuẩn hóa cách viết: không kiểm tra số điện thoại còn hoạt động, không kiểm tra phường xã có thật và không chuyển địa chỉ cũ sang địa giới hành chính mới.

## Các file

- `chuan_hoa.py`
- `doi_chieu.py`
- `lam_sach.py`
- `quy_tac.py`
- `tao_du_lieu.py`
- `thu_ham.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
