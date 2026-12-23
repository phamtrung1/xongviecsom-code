# In phiếu giao hàng hàng loạt khổ A6 từ file Excel đơn hàng bằng Python

▶ Video hướng dẫn: https://youtu.be/swT9Aq2_6eA

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas, openpyxl 3.1.5, fpdf2 2.9.0 và pypdf (pip install pandas openpyxl fpdf2 pypdf). Phông chữ Be Vietnam Pro (bản Regular và Bold) tải từ kho github.com/google/fonts, thư mục ofl/bevietnampro, phát hành theo giấy phép SIL Open Font License 1.1; file OFL.txt được để kèm cạnh phông. Tên shop, số điện thoại của shop, phí giao hàng và mức miễn phí trong file cau_hinh.py chỉ là ví dụ của một tiệm giả định. Nhãn in ra là nhãn của shop, không thay thế vận đơn của đơn vị vận chuyển; khi in, hãy chọn tỷ lệ 100% và in thử một tờ trước.

## Các file

- `cau_hinh.py`
- `gop_don.py`
- `in_nhan.py`
- `kiem_tra_pdf.py`
- `mau_nhan.py`
- `tao_du_lieu.py`
- `thu_sdt.py`
- `xuat_cho_video.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
