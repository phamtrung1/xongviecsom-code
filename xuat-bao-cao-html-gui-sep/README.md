# Báo cáo HTML từ Excel: gửi sếp xem trên điện thoại bằng Python, 1 file duy nhất

▶ Video hướng dẫn: https://youtu.be/8naJTdiVVPk

## Cách chạy

```bash
pip install pandas openpyxl
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl); phần dựng HTML chỉ dùng thư viện chuẩn của Python. Dữ liệu bán hàng là dữ liệu giả lập, tạo bằng seed cố định, không phải số liệu của công ty nào. Trang HTML là bản chụp số liệu tại lúc tạo, không tự cập nhật, không có mật khẩu: ai nhận được file là xem được toàn bộ số liệu. Mỗi ứng dụng nhắn tin hoặc email xử lý tệp HTML một kiểu, video không thử trên các ứng dụng đó, hãy tự gửi thử cho chính mình trước khi gửi sếp. Script chưa xử lý trường hợp tháng trước không có đơn hoặc mục tiêu bằng 0 (chia cho 0).

## Các file

- `chi_so.py`
- `dung_html.py`
- `kiem_tra_moi_truong.py`
- `tao_bao_cao_html.py`
- `tao_du_lieu_mau.py`
- `tao_file_loi.py`
- `thu_escape.py`
- `xem_chi_so.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
