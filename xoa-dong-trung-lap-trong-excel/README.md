# Xóa dữ liệu trùng Excel: khác hoa thường, khác dấu cách, gần giống (Python)

▶ Video hướng dẫn: https://youtu.be/-aYWO1FIWMA

## Cách chạy

```bash
pip install pandas openpyxl
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Danh bạ 405 dòng là dữ liệu giả lập, tạo bằng seed cố định, không phải thông tin của người nào. Script giả định số điện thoại di động Việt Nam 10 số, chỉ so cặp nghi trùng trong cùng tỉnh thành, và ba ngưỡng độ giống 0,85, 0,80, 0,90 là do mình chọn cho dữ liệu mẫu: hãy thử trên bản sao dữ liệu của bạn và đọc sheet Đã xóa trước khi dùng kết quả.

## Các file

- `chuan_hoa.py`
- `kiem_tra_moi_truong.py`
- `tao_du_lieu_mau.py`
- `them_file_loi.py`
- `thu_chuan_hoa.py`
- `xem_file_tho.py`
- `xoa_trung.py`
- `xuat_hinh_anh.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
