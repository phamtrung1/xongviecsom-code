# Danh sách sinh nhật nhân viên theo tháng từ Excel, tạo thiệp hàng loạt bằng Python

▶ Video hướng dẫn: https://youtu.be/i-O-i0N_gac

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas, openpyxl, Pillow và pypdf (pip install pandas openpyxl pillow pypdf; pypdf chỉ dùng để kiểm tra lại file PDF). Phông chữ Be Vietnam Pro (bản Regular và Bold) tải từ kho github.com/google/fonts, thư mục ofl/bevietnampro, phát hành theo giấy phép SIL Open Font License 1.1; file OFL.txt được để kèm cạnh phông. Quy ước trong cau_hinh.py (chúc vào ngày làm việc liền trước khi sinh nhật rơi vào ngày nghỉ, người sinh 29/02 chúc ngày 28/02 năm không nhuận, danh sách ngày lễ) chỉ là VÍ DỤ của một công ty giả định: danh sách ngày lễ chưa có Tết Nguyên đán và ngày nghỉ bù, hãy điền theo thông báo nghỉ lễ chính thức mỗi năm. Ngày sinh là thông tin cá nhân của nhân viên: chỉ chia sẻ file lịch sinh nhật cho người cần biết.

## Các file

- `cau_hinh.py`
- `tao_du_lieu.py`
- `tao_file_chi_nhanh.py`
- `tao_thiep.py`
- `thong_ke_sinh_nhat.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
