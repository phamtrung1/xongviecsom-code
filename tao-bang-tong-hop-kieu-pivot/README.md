# Pivot table Python: tạo bảng tổng hợp bằng pandas, có cộng, đếm, phần trăm

▶ Video hướng dẫn: https://youtu.be/HObqz3oXy9k

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Dữ liệu là 600 đơn hàng giả lập của một công ty giả định, tạo bằng seed 2057. File Excel do script ghi ra chứa giá trị đã tính sẵn, không phải PivotTable thật của Excel nên không kéo thả hay làm mới được. Hành vi của pandas với ô trống ở cột dùng để nhóm có thể khác giữa các phiên bản: hãy luôn so tổng của bảng tổng hợp với tổng dữ liệu gốc. Mình chưa đo hiệu năng với file lớn.

## Các file

- `kiem_tra_moi_truong.py`
- `kiem_tra_o_trong.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `tong_hop.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
