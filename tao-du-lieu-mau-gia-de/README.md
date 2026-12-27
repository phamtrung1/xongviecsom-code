# Tạo dữ liệu mẫu Excel để thử code: nhờ AI viết script mà không lộ dữ liệu thật

▶ Video hướng dẫn: https://youtu.be/oyr9OWTfKF4

## Cách chạy

```bash
pip install pandas openpyxl
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl); phần sinh dữ liệu giả chỉ dùng mô-đun random có sẵn của Python. File du_lieu_that/nhan_su_T11_2026.xlsx trong video chỉ ĐÓNG VAI file thật và chính nó cũng là dữ liệu tổng hợp (seed 2026). Danh sách cột nhạy cảm nằm ở đầu file doc_khuon.py: hãy khai đủ theo tiêu đề cột trong file của bạn. Trước khi chia sẻ khuon.json hay yeu_cau_gui_ai.txt, hãy tự đọc lại: khuôn không chứa tên hay số giấy tờ, nhưng vẫn có danh sách phòng ban, chi nhánh và khoảng lương. Việc dùng công cụ AI nào, với loại dữ liệu nào, hãy tuân theo quy định của công ty bạn.

## Các file

- `doc_khuon.py`
- `so_sanh.py`
- `tao_du_lieu_gia.py`
- `tao_file_that.py`
- `tao_yeu_cau.py`
- `thu_ban_dau.py`
- `tinh_luong.py`
- `tinh_luong_ban_dau.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
