# Kiểm tra tồn quỹ bằng Python: tìm ngày âm quỹ, soát lỗi sổ quỹ tiền mặt

▶ Video hướng dẫn: https://youtu.be/q2WM0T_meEw

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Sổ quỹ, kỳ kiểm tra, tồn đầu kỳ và cách đánh số chứng từ (PT, PC) trong file quy_dinh.py chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo sổ quỹ của bạn. Script đọc file CSV (UTF-8) có số tiền là số nguyên, tính theo đúng số tiền đã gõ trong sổ (kể cả dòng bị đánh dấu lỗi), không có giờ giao dịch nên ngày âm trong ngày phụ thuộc thứ tự ghi sổ. Script không thay thế kiểm kê tiền mặt thực tế; khi áp dụng chế độ kế toán, hãy đối chiếu với quy định đang hiệu lực và hỏi kế toán trưởng của bạn.

## Các file

- `kiem_tra_quy.py`
- `quy_dinh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
