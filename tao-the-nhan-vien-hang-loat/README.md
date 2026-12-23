# Tạo thẻ nhân viên hàng loạt bằng Python: ảnh, mã QR, họ tên tiếng Việt từ Excel

▶ Video hướng dẫn: https://youtu.be/O-1EXAhpL4M

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12 và các thư viện pandas, openpyxl, Pillow, fpdf2, pypdf (pip install pandas openpyxl pillow fpdf2 pypdf); phiên bản cụ thể được in ở cuối lần chạy kiem_tra.py. File ma_qr.py là bộ tạo mã QR viết bằng Python thuần cho mục đích minh họa (chế độ byte, mức sửa lỗi M, tối đa khoảng 100 byte); khi dùng thật, nên dùng thư viện đã được kiểm thử rộng rãi như qrcode hoặc segno, và luôn quét thử bằng điện thoại trên bản in. Mã QR trong video chỉ chứa tiền tố công ty và mã nhân viên, không chứa thông tin cá nhân. Phông Be Vietnam Pro (Regular, Bold) lấy từ kho github.com/google/fonts, thư mục ofl/bevietnampro, theo giấy phép SIL Open Font License 1.1; file OFL.txt để kèm cạnh phông.

## Các file

- `cau_hinh.py`
- `chuan_hoa.py`
- `doc_qr.py`
- `kiem_tra.py`
- `loi_unicode.py`
- `ma_qr.py`
- `tao_du_lieu.py`
- `tao_the.py`
- `thu_noi_dung_qr.py`
- `ve_the.py`
- `xuat_cho_video.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
