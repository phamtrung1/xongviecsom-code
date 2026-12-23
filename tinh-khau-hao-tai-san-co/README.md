# Tính khấu hao tài sản cố định bằng Python: cả danh sách, theo ngày, ra Excel

▶ Video hướng dẫn: https://youtu.be/HyZXsRVTXYM

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Mọi thiết lập (năm tính, ngưỡng nguyên giá, tên cột, định dạng ngày) nằm trong file quy_dinh.py. Script tính khấu hao theo phương pháp đường thẳng với giá trị thanh lý ước tính bằng 0, tháng đầu và tháng thanh lý tính theo số ngày; đây là cách làm minh họa, không phải tư vấn kế toán hay thuế. Thông tư 45/2013/TT-BTC đã được sửa đổi, bổ sung: trước khi dùng thật, hãy đối chiếu văn bản đang có hiệu lực và chính sách kế toán của doanh nghiệp bạn.

## Các file

- `khau_hao.py`
- `kiem_tra_cheo.py`
- `lam_tron.py`
- `mot_tai_san.py`
- `quy_dinh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
