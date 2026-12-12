# Lọc hợp đồng sắp hết hạn bằng Python: nhắc hạn và xuất báo cáo Excel cho nhân sự

▶ Video hướng dẫn: https://youtu.be/F6fwJ6Fn6h4

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Mốc nhắc 30 và 60 ngày, hạn phản hồi 7 ngày, tên cột và giá trị trạng thái nằm trong file quy_dinh.py và chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo quy trình nhân sự của bạn. Script chỉ lọc danh sách và tạo bản nháp thông báo, không gửi thông báo, không tự đổi loại hợp đồng và không xét các trường hợp ngoại lệ của Bộ luật Lao động; khi quyết định gia hạn, ký mới hay chấm dứt hợp đồng, hãy đối chiếu văn bản pháp luật đang có hiệu lực.

## Các file

- `doc_ngay.py`
- `nhac_han.py`
- `quy_dinh.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `thu_doc_ngay.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
