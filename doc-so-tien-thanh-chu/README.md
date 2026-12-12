# Đọc số tiền thành chữ tiếng Việt bằng Python, in hàng loạt phiếu chi PDF

▶ Video hướng dẫn: https://youtu.be/XRBM9d49B9Q

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, openpyxl 3.1.5, fpdf2 2.9.0 và pypdf 7.1.1 (pip install openpyxl fpdf2 pypdf). Phông chữ Be Vietnam Pro (bản Regular và Bold) tải từ kho github.com/google/fonts, thư mục ofl/bevietnampro, phát hành theo giấy phép SIL Open Font License 1.1; file OFL.txt được để kèm cạnh phông. Phiếu chi trong video là mẫu minh họa với tên công ty giả định, không phải biểu mẫu chính thức: hãy nhờ kế toán của bạn kiểm tra mẫu chứng từ trước khi dùng thật.

## Các file

- `ca_kho.py`
- `dau_vao_la.py`
- `doc_ngay_tho.py`
- `doc_so.py`
- `font_mac_dinh.py`
- `in_phieu_chi.py`
- `kiem_tra_pdf.py`
- `mau_phieu.py`
- `tao_du_lieu.py`
- `xuat_cho_video.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
