# Lập bảng kê hóa đơn đầu vào từ nhiều file XML hóa đơn điện tử bằng Python

▶ Video hướng dẫn: https://youtu.be/WNsrVYKCjYs

## Cách chạy

```bash
pip install pandas openpyxl
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). File XML hóa đơn, tên công ty, mã số thuế và số tiền trong video đều là dữ liệu giả lập do mình tự tạo với seed cố định, không phải hóa đơn của ai. Cấu trúc thẻ XML là bản đơn giản hóa: file hóa đơn điện tử thật có nhiều thẻ hơn và có thể khác tên thẻ, nên bạn cần sửa phần đọc thẻ cho khớp với file của mình. Bảng kê trong video là bảng đối chiếu nội bộ, không phải mẫu bảng kê nộp cho cơ quan thuế và không thay thế việc kiểm tra theo quy định hiện hành.

## Các file

- `hoa_don.py`
- `kiem_tra_moi_truong.py`
- `tao_du_lieu_mau.py`
- `them_file_loi.py`
- `thu_ham.py`
- `tong_hop.py`
- `xem_file_tho.py`
- `xuat_hinh_anh.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
