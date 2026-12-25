# Tạo báo giá tự động bằng Python: từ bảng giá Excel ra file PDF đẹp

▶ Video hướng dẫn: https://youtu.be/YSgyYpkA0ZA

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, openpyxl 3.1.5, fpdf2 2.9.0 và pypdf 7.1.1 (pip install openpyxl fpdf2 pypdf). Phông chữ Be Vietnam Pro (bản Regular và Bold) tải từ kho github.com/google/fonts, thư mục ofl/bevietnampro, phát hành theo giấy phép SIL Open Font License 1.1; file OFL.txt được để kèm cạnh phông. Tên shop, khách hàng, số điện thoại và mức chiết khấu, phí giao hàng trong video đều là giả định: hãy sửa file cau_hinh.py theo chính sách của shop bạn. Script không tính thuế và báo giá không thay cho hóa đơn; nếu cần kê khai hay xuất hóa đơn, hãy hỏi kế toán của bạn.

## Các file

- `cau_hinh.py`
- `doc_du_lieu.py`
- `kiem_tra_pdf.py`
- `mau_bao_gia.py`
- `tao_bao_gia.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `thu_khop_ma.py`
- `xuat_cho_video.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
