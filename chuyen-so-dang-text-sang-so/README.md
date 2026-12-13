# Chuyển text sang số Excel bằng Python: số có dấu chấm, dấu phẩy, VNĐ

▶ Video hướng dẫn: https://youtu.be/hKE-4HHOszk

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Danh sách cột số, cột được phép có phần lẻ và tên tệp nằm ở đầu file chuyen_ca_file.py: hãy sửa cho khớp dữ liệu của bạn. Script chỉ phân biệt hai quy ước (kiểu Việt 1.250,5 và kiểu Mỹ 1,250.5); quy ước được suy ra từ bằng chứng của cột, hoặc của cả file khi cột không có bằng chứng, nên hãy soát vài ô ở những cột được báo 'theo cả file'. Cột tiền được giả định là tiền đồng không có phần lẻ. Ô không đọc được được giữ nguyên chữ gốc và đưa vào sheet Cần kiểm tra, script không tự đoán. Dữ liệu là dữ liệu giả lập, không phải số liệu của công ty nào.

## Các file

- `cach_nhanh.py`
- `chuyen_ca_file.py`
- `chuyen_so.py`
- `kiem_tra.py`
- `tao_du_lieu.py`
- `thu_ham.py`
- `xem_tho.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
