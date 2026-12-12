# Làm tròn số tiền Excel: chia tổng cho nhiều dòng, khớp từng đồng bằng Python

▶ Video hướng dẫn: https://youtu.be/Tm-1PMgJKkY

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12 và thư viện openpyxl (pip install openpyxl); phần tính toán chỉ dùng thư viện có sẵn của Python, gồm fractions. Dữ liệu là dữ liệu tổng hợp tạo bằng seed cố định, công ty và chi nhánh là giả định. Lô ví dụ chính được chọn có chủ đích để tổng làm tròn từng dòng bị lệch, nên tỷ lệ lệch điển hình nằm ở phần thống kê 2.000 lô. Phần nói về hàm ROUND của Excel dẫn theo tài liệu của Microsoft, không được chạy trong video. Quy định làm tròn trên chứng từ, hóa đơn và thuế hãy hỏi kế toán trưởng của bạn.

## Các file

- `lam_tron_python.py`
- `lam_tron_thuong.py`
- `loi_hay_gap.py`
- `phan_bo.py`
- `tao_du_lieu.py`
- `thong_ke_lech.py`
- `xuat_cho_video.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
