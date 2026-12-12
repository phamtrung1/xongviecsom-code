# Viết hàm Python dùng lại nhiều lần: gom code xử lý Excel thành công cụ riêng

▶ Video hướng dẫn: https://youtu.be/yjdnIy3FZJs

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Dữ liệu trong video là ba file CSV giả lập do script tạo ra với số khởi tạo cố định 76, không phải dữ liệu thật của ai. Bộ công cụ chỉ đọc file CSV, chỉ hiểu số tiền viết kiểu Việt Nam (dấu chấm ngăn hàng nghìn), coi số âm và số có phần lẻ là không đọc được, và chỉ đếm chứ không liệt kê các dòng bị bỏ qua. Hãy chạy thử trên một bản sao dữ liệu của bạn và đối chiếu với kết quả bạn tính tay trước khi dùng thật.

## Các file

- `cong_cu_excel.py`
- `dung_ham.py`
- `ham_dau_tien.py`
- `kiem_thu.py`
- `loi_hay_gap.py`
- `tao_du_lieu.py`
- `thu_file_thieu_cot.py`
- `truoc_khi_viet_ham.py`
- `xuat_cho_video.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
