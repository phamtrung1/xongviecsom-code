# Trộn thư Word Excel bằng Python: tạo hàng loạt quyết định, thư mời từng file

▶ Video hướng dẫn: https://youtu.be/mNX3YPUvtrM

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12 và openpyxl 3.1.5 (pip install openpyxl); phần đọc, ghi file Word chỉ dùng thư viện chuẩn (zipfile, re, xml). Script chỉ điền ô trong phần thân văn bản, chưa xử lý đầu trang, chân trang và khung văn bản (text box), và không xuất PDF. Mẫu quyết định, thư mời và tên công ty trong video là giả định, chỉ để minh họa, không phải biểu mẫu chính thức: hãy dùng mẫu mà công ty bạn đã ban hành.

## Các file

- `kiem_tra.py`
- `tao_du_lieu.py`
- `tao_mau.py`
- `thay_ngay_tho.py`
- `tron_thu.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
