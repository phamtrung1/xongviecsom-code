# Lập sổ chi tiết công nợ từng khách hàng bằng Python từ danh sách giao dịch

▶ Video hướng dẫn: https://youtu.be/ehSnANVM3AM

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Quy định kỳ lập sổ, loại giao dịch ghi Nợ hoặc ghi Có và tên cột nằm trong file quy_dinh.py, chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo phần mềm kế toán, chế độ kế toán và mẫu sổ mà doanh nghiệp bạn đang áp dụng. Bố cục sổ trong video gần giống mẫu sổ chi tiết thanh toán với người mua nhưng không phải mẫu chính thức. Script không thay thế việc đối chiếu công nợ với khách hàng và không xử lý chênh lệch tỷ giá, dự phòng nợ phải thu khó đòi hay tuổi nợ.

## Các file

- `quy_dinh.py`
- `so_cong_no.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
