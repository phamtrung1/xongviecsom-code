# Regex tiếng Việt trong Python: tách số điện thoại, email, mã đơn từ ghi chú Excel

▶ Video hướng dẫn: https://youtu.be/8L6BWmTxmso

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl); thư viện re và unicodedata có sẵn trong Python. Dữ liệu là nhật ký chăm sóc khách hàng giả lập (tên, số điện thoại, email, mã số thuế đều là giả), tạo bằng seed 78. Danh sách đầu số di động (03, 05, 07, 08, 09) và dạng mã đơn DH + 6 chữ số là giả định của video: hãy cập nhật theo đầu số thực tế và quy ước mã của công ty bạn. Mẫu email chỉ kiểm tra hình dạng, không xác minh địa chỉ có tồn tại.

## Các file

- `loi_hay_gap.py`
- `mau_regex.py`
- `so_sanh_cach_cu.py`
- `tach_thong_tin.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `thu_mau.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
