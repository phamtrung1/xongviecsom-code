# Xóa khoảng trắng thừa trong Excel hàng loạt bằng Python: ký tự ẩn, xuống dòng

▶ Video hướng dẫn: https://youtu.be/FJXWNM0-lPg

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Dữ liệu là dữ liệu giả lập tạo bằng số khởi tạo cố định 95. Script chỉ làm sạch ô chữ, đọc sheet đầu tiên, ghi file mới chỉ giữ dữ liệu (không giữ định dạng và công thức của file gốc) và không tự xóa dòng trùng. Hãy sao lưu file gốc và kiểm tra bằng một phép tra cứu thật của bạn trước khi dùng kết quả.

## Các file

- `lam_sach.py`
- `tao_du_lieu.py`
- `vi_du_nho.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
