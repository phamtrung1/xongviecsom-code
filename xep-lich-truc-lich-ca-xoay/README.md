# Xếp lịch ca làm việc xoay vòng công bằng cả tháng bằng Python, xuất Excel

▶ Video hướng dẫn: https://youtu.be/I5mkLb6pnCE

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, openpyxl 3.1.5 và pandas 3.1.1 (pip install openpyxl pandas). Phần xếp lịch chỉ dùng thư viện có sẵn của Python; openpyxl dùng để ghi file Excel, pandas chỉ dùng để đọc lại file khi làm hình minh họa. Giờ ca, số người cần, giờ nghỉ tối thiểu giữa hai ca và số ngày làm liền tối đa nằm trong quy_dinh.py và chỉ là VÍ DỤ của một cửa hàng giả định: hãy sửa theo nội quy lao động, thỏa thuận và văn bản pháp luật đang có hiệu lực mà đơn vị bạn áp dụng. Script không biết lịch của tháng trước, chỉ đếm số ca, không tính giờ làm hay tiền lương.

## Các file

- `can_bang.py`
- `kiem_tra.py`
- `luat.py`
- `quy_dinh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `xep_lich.py`
- `xoay_vong_tho.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
