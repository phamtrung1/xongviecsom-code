# Chạy Python theo lịch mỗi sáng: Windows Task Scheduler và Mac

▶ Video hướng dẫn: https://youtu.be/jOQT6ZLpL34

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl); phần tạo tệp cài lịch chỉ dùng thư viện chuẩn của Python. Phần chạy theo lịch trong video là MÔ PHỎNG (gọi script từ một thư mục khác với môi trường tối thiểu), không phải Task Scheduler hay launchd thật. Tệp lệnh schtasks và tệp plist do tao_lich.py ghi ra chỉ được kiểm tra hình thức, chưa được cài thử trên máy Windows hay Mac: hãy sửa đường dẫn trong phần cấu hình, chạy thử ngay bằng lệnh chạy thử, rồi mới chờ đến giờ hẹn. Tên công ty và dữ liệu đơn hàng đều là giả định.

## Các file

- `bao_cao_ngay_tho.py`
- `bao_cao_sang.py`
- `chay_nhu_lich.py`
- `mo_phong_14_sang.py`
- `tao_du_lieu.py`
- `tao_lich.py`
- `xem_nhat_ky.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
