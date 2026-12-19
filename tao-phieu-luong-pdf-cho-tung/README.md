# Tạo phiếu lương PDF cho từng nhân viên bằng Python, mỗi file một mật khẩu

▶ Video hướng dẫn: https://youtu.be/gEPiddH-me4

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1, openpyxl 3.1.5, fpdf2 2.9.0 và pypdf 7.1.1 (pip install pandas openpyxl fpdf2 pypdf cryptography). Thuật toán mã hóa AES của pypdf cần thêm thư viện cryptography. Phông chữ Be Vietnam Pro (bản Regular và Bold) tải từ kho github.com/google/fonts, thư mục ofl/bevietnampro, theo giấy phép SIL Open Font License 1.1; file OFL.txt được để kèm cạnh phông. Công thức tính thực lĩnh, ngày công chuẩn, hệ số tăng ca và mẫu phiếu chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo quy chế lương của bạn và nhờ kế toán kiểm tra. Mật khẩu chủ trong demo là chuỗi viết sẵn chỉ để chạy thử; khi dùng thật hãy đặt qua biến môi trường MAT_KHAU_NHAN_SU. Mật khẩu PDF chỉ ngăn người mở nhầm, không thay thế việc phân quyền và bảo quản dữ liệu lương.

## Các file

- `kiem_tra.py`
- `mo_khong_mat_khau.py`
- `phieu_luong.py`
- `tao_du_lieu.py`
- `tao_phieu.py`
- `xuat_cho_video.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
