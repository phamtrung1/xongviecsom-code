# Định dạng Excel bằng Python: tô màu có điều kiện, định dạng số, cố định dòng tiêu đề

▶ Video hướng dẫn: https://youtu.be/PwiPTyf0s7s

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Dữ liệu công nợ là dữ liệu giả lập, tạo bằng seed cố định, không phải của công ty nào. Demo không mở Excel hay phần mềm bảng tính nào: luật tô màu được đọc lại từ file bằng openpyxl, còn hình bảng màu trong video là trang HTML do demo vẽ lại theo cùng quy tắc, không phải ảnh chụp Excel. Cột số ngày quá hạn là giá trị tính sẵn đến ngày chốt 30/11/2026, không tự đổi theo ngày mở file. Dấu phân cách hàng nghìn khi hiển thị phụ thuộc cài đặt vùng của máy bạn. Hãy thử trên bản sao trước khi áp dụng cho file thật.

## Các file

- `dinh_dang.py`
- `kiem_tra_lai.py`
- `kiem_tra_moi_truong.py`
- `loi_hay_gap.py`
- `tao_du_lieu.py`
- `tao_file_thieu_cot.py`
- `xem_file_tho.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
