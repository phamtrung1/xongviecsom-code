# Tìm từ khóa trong nhiều file Word PDF Excel bằng Python, xuất danh sách file

▶ Video hướng dẫn: https://youtu.be/0WFrTdvNriM

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, openpyxl 3.1.5 và pypdf 7.1.1 (pip install openpyxl pypdf); phần đọc file Word chỉ dùng thư viện có sẵn zipfile và xml.etree. Thư viện fpdf2 2.9.0 và Pillow chỉ dùng để tạo kho tài liệu mẫu. Phông Be Vietnam Pro (bản Regular và Bold, giấy phép SIL Open Font License 1.1, tải từ github.com/google/fonts, thư mục ofl/bevietnampro) được dùng để in PDF mẫu có dấu tiếng Việt; file OFL.txt để kèm cạnh phông. Script chỉ đọc chữ có sẵn trong file: chưa đọc bản scan, ảnh (cần OCR), file .doc/.xls đời cũ, đầu trang, chân trang và chú thích của file Word.

## Các file

- `doc_file.py`
- `doi_chieu.py`
- `tao_du_lieu.py`
- `tim_tho.py`
- `tim_tu_khoa.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
