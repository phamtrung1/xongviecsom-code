# Đọc file Excel bằng Python với pandas: 10 thao tác đọc, ghi dùng hằng ngày

▶ Video hướng dẫn: https://youtu.be/9tB0nA1rH7Y

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Sổ xuất kho của Công ty TNHH Minh An là dữ liệu giả lập, tạo bằng seed cố định; công ty, mã nhân viên và số liệu đều không có thật. Các tham số header=3, skipfooter=1 và định dạng ngày %d/%m/%Y được viết cho file mẫu: hãy mở file của bạn ra xem và sửa cho khớp trước khi dùng. Khi ghi vào file có sẵn, hãy giữ một bản sao lưu, vì openpyxl không đọc được mọi thành phần của file Excel.

## Các file

- `doc_co_ban.py`
- `doc_quy.py`
- `doc_sach.py`
- `ghi_bao_cao.py`
- `kiem_tra_lai.py`
- `loi_thuong_gap.py`
- `tao_du_lieu.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
