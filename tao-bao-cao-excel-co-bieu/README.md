# Báo cáo Excel tự động mỗi tháng bằng Python: có sẵn biểu đồ, không làm tay

▶ Video hướng dẫn: https://youtu.be/mlMLPWq8YCc

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Dữ liệu là đơn hàng giả lập của một công ty giả định, tạo bằng seed cố định. Tên cột, định dạng ngày, mẫu tên file và trạng thái không tính doanh thu nằm trong cau_hinh.py: hãy sửa theo file xuất từ phần mềm bán hàng của bạn. Doanh thu trong script là tổng thành tiền của đơn không hủy, chưa trừ hàng trả lại hay chiết khấu sau bán. Hình biểu đồ trong video được vẽ lại từ số liệu trong file, không phải ảnh chụp Excel; hãy mở file thật trên máy người nhận để xem biểu đồ hiển thị ra sao.

## Các file

- `bao_cao_thang.py`
- `cau_hinh.py`
- `kiem_tra_bao_cao.py`
- `tao_du_lieu.py`
- `thu_vung_co_dinh.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
