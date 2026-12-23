# Tổng hợp khảo sát Google Form bằng Python: CSV ra báo cáo Excel có biểu đồ

▶ Video hướng dẫn: https://youtu.be/mMPUoNlFHnk

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn viết cho Python 3.12, cần pandas và openpyxl (pip install pandas openpyxl). Mọi thứ phụ thuộc vào Form của bạn (nguyên văn câu hỏi, ngày mở và đóng khảo sát, định dạng dấu thời gian, danh sách lựa chọn của câu hộp kiểm, ngưỡng hài lòng) nằm trong cau_hinh.py: hãy sửa cho khớp trước khi chạy. Script nhận diện phiếu trùng bằng mã nhân viên nên không áp dụng cho khảo sát ẩn danh; sheet Dữ liệu sạch và Cần kiểm tra có mã nhân viên, hãy bỏ hai sheet này trước khi gửi báo cáo cho nhiều người.

## Các file

- `cau_hinh.py`
- `sua_cau_hoi.py`
- `tao_du_lieu.py`
- `thu_bay.py`
- `tong_hop.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
