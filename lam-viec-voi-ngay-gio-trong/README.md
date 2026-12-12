# Xử lý ngày tháng Python: thứ trong tuần, ngày làm việc, ngày lễ và hạn chót

▶ Video hướng dẫn: https://youtu.be/vgO1J7dEVzs

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chỉ dùng thư viện chuẩn của Python 3.12 (datetime, calendar, csv), không cần cài thêm gì. Lịch nghỉ trong lich_nghi.py và ngay_nghi_them.csv là lịch MẪU của một công ty giả định, chỉ được nhập cho khoảng 19/04/2027 đến 31/08/2027; script cố ý từ chối tính ngoài khoảng đó. Ngày nghỉ Tết Âm lịch, Giỗ Tổ Hùng Vương và ngày liền kề Quốc khánh thay đổi theo từng năm: hãy chép từ thông báo chính thức của năm và quy định của công ty bạn. Quy ước đếm hạn (không tính ngày nhận) chỉ là ví dụ, không phải tư vấn pháp lý.

## Các file

- `bay_ngay_thang.py`
- `co_ban.py`
- `han_chot.py`
- `lich_nghi.py`
- `ngay_nghi_them.csv`
- `tao_du_lieu.py`
- `tinh_han.py`
- `xem_lich.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
