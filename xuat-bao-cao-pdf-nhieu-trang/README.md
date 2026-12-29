# Xuất báo cáo PDF từ Excel bằng Python: nhiều trang, có biểu đồ và bảng

▶ Video hướng dẫn: https://youtu.be/p13yJ2-adPk

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12.13, pandas 3.1.1, openpyxl 3.1.5, fpdf2 2.9.0, pypdf 7.1.1 và Pillow 13.0.0 (pip install pandas openpyxl fpdf2 pypdf pillow). Phông chữ Be Vietnam Pro (Regular và Bold) lấy từ kho github.com/google/fonts, thư mục ofl/bevietnampro, theo giấy phép SIL Open Font License 1.1; file OFL.txt được để kèm cạnh phông. Tên công ty, khách hàng và mọi số liệu đều là giả định. Cách tính tỷ lệ giao thành công và đúng hạn trong video chỉ là một cách định nghĩa: hãy thống nhất định nghĩa với khách hàng hoặc lãnh đạo trước khi gửi báo cáo thật. File PDF không phải là bản khóa chống sửa; muốn chứng minh tài liệu chưa bị thay đổi, bạn cần chữ ký số.

## Các file

- `bieu_do.py`
- `cau_hinh.py`
- `kiem_tra_pdf.py`
- `mau_bao_cao.py`
- `ngay_tho.py`
- `phien_ban.py`
- `so_lieu.py`
- `tao_du_lieu.py`
- `xuat_cho_video.py`
- `xuat_pdf.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
