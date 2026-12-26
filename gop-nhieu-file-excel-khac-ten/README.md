# Gộp file Excel khác tên cột bằng Python: tự khớp SĐT, Số điện thoại, Phone

▶ Video hướng dẫn: https://youtu.be/f0Za336ych4

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl); khớp gần đúng dùng thư viện chuẩn difflib. Toàn bộ 8 file công nợ là dữ liệu giả lập tạo bằng seed cố định: tên cửa hàng, số điện thoại, email đều là giả. Từ điển tên cột trong video chỉ là ví dụ: hãy thay bằng các cách đặt tên mà phòng ban, chi nhánh của bạn thực sự dùng. Quy tắc kiểm tra số điện thoại chỉ xét số chữ số và đầu số, không kiểm tra số đó có tồn tại hay không.

## Các file

- `ghep_thang.py`
- `gop_khac_ten.py`
- `khop_cot.py`
- `neu_tu_doan.py`
- `tao_du_lieu.py`
- `them_tu_dien.py`
- `thu_ham.py`
- `tu_dien_cot.json`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
