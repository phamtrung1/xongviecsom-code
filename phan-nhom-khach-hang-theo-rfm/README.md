# Phân tích khách hàng RFM bằng Python: ai mua nhiều, ai sắp rời bỏ shop online

▶ Video hướng dẫn: https://youtu.be/UYBufBpxAoU

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Mọi mốc chấm điểm và quy tắc chia nhóm nằm trong file quy_tac.py và chỉ là VÍ DỤ cho một shop gốm giả định: hãy sửa ngày chốt, mốc số ngày, mốc số đơn theo chu kỳ mua thực tế của khách shop bạn. Dữ liệu trong video là dữ liệu tổng hợp (tên, số điện thoại đều giả). Khi dùng danh sách khách thật để gọi điện, nhắn tin, hãy chỉ liên hệ khách đã đồng ý nhận thông tin và tuân thủ quy định về bảo vệ dữ liệu cá nhân đang có hiệu lực.

## Các file

- `khong_lam_sach.py`
- `mot_khach.py`
- `quy_tac.py`
- `rfm.py`
- `tao_du_lieu.py`
- `thu_qcut.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
