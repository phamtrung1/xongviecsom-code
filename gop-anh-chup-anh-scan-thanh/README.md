# Gộp ảnh thành file PDF bằng Python: ảnh chụp, ảnh scan theo từng thư mục hồ sơ

▶ Video hướng dẫn: https://youtu.be/OUUHKHy9rUw

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, Pillow 13.0.0, fpdf2 2.9.0 và pypdf 7.1.1 (pip install pillow fpdf2 pypdf). Phông chữ Be Vietnam Pro (bản Regular và Bold) tải từ kho github.com/google/fonts, thư mục ofl/bevietnampro, phát hành theo giấy phép SIL Open Font License 1.1; file OFL.txt được để kèm cạnh phông. Script không sửa hay xóa ảnh gốc, nhưng ảnh trong PDF đã được thu nhỏ và nén lại: hãy giữ ảnh gốc và hỏi kế toán trưởng về quy định lưu trữ chứng từ của đơn vị trước khi dùng bản PDF thay cho bản gốc.

## Các file

- `bo_sung_anh.py`
- `gop_ho_so.py`
- `gop_nhanh.py`
- `kiem_tra_pdf.py`
- `tao_du_lieu.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
