# Bỏ dấu tiếng Việt trong Excel bằng Python và tạo mã khách hàng không trùng

▶ Video hướng dẫn: https://youtu.be/xs2dPo1rPEc

## Cách chạy

```bash
pip install pandas openpyxl
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Danh sách khách hàng là dữ liệu giả lập, tạo bằng seed cố định, tên người và số điện thoại đều là giả. Script nhận diện một khách bằng tên đã bỏ dấu cộng số điện thoại đã chuẩn hóa: khách đổi số điện thoại sẽ nhận mã mới, và hai người trùng tên khác số được liệt kê để bạn xem tay. Hãy giữ và sao lưu file so_ma_khach_hang.csv, vì đó là nơi script nhớ mã đã cấp.

## Các file

- `kiem_tra_moi_truong.py`
- `lam_sach.py`
- `tao_du_lieu_mau.py`
- `tao_ma_khach_hang.py`
- `them_file_loi.py`
- `thu_bo_dau.py`
- `xem_file_tho.py`
- `xuat_hinh_anh.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
