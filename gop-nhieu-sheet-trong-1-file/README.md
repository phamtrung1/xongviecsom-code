# Gộp nhiều sheet Excel trong 1 file thành 1 bảng dữ liệu chuẩn bằng Python

▶ Video hướng dẫn: https://youtu.be/Rg-Gyzmvnek

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Sổ chi phí trong video là dữ liệu giả lập của Công ty TNHH Thiết bị Sao Mai (tên giả định), tạo bằng seed cố định. Script bỏ qua mọi sheet ẩn, chỉ gộp sheet có tên theo mẫu tháng (T01, Tháng 2, T3-2026...), đọc ngày dạng chữ theo kiểu ngày/tháng/năm và số tiền theo đơn vị đồng không có phần lẻ: hãy xem lại các giả định này trước khi dùng cho file của bạn. pandas và openpyxl không tự tính lại công thức, chỉ đọc giá trị đã được lưu trong file.

## Các file

- `ghi_excel.py`
- `gop_ngay_tho.py`
- `gop_sheet.py`
- `kiem_tra_moi_truong.py`
- `quy_tac.py`
- `tao_du_lieu.py`
- `them_sheet_trung.py`
- `thu_cong_thuc.py`
- `thu_ham.py`
- `xem_cac_sheet.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
