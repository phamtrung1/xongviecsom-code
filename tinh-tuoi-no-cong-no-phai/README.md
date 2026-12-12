# Tính tuổi nợ công nợ phải thu bằng Python: nhóm 0–30, 31–60, trên 90 ngày ra Excel

▶ Video hướng dẫn: https://youtu.be/7KRMjfmv7dE

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Ngày chốt, cách tính tuổi nợ (từ ngày hóa đơn hay từ ngày đến hạn) và các mốc nhóm nằm trong file quy_dinh.py và chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo chính sách công nợ và chế độ kế toán công ty bạn áp dụng. Script chỉ phân nhóm tuổi nợ, không trích lập dự phòng nợ phải thu khó đòi; phần đó cần đối chiếu văn bản pháp luật đang có hiệu lực và ý kiến của kế toán trưởng.

## Các file

- `quy_dinh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `tinh_tuoi_no.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
