# Bảng phân bổ chi phí trả trước tự động bằng Python và Excel, khớp từng đồng

▶ Video hướng dẫn: https://youtu.be/lM2oU6flRd0

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Sổ theo dõi 30 khoản chi phí trả trước là dữ liệu giả lập của một công ty giả định, tạo bằng seed cố định. Script chia đều theo tháng (không chia theo số ngày), lấy phần nguyên đồng và dồn phần lẻ vào tháng cuối; tháng bắt đầu và số tháng phân bổ lấy nguyên từ sổ theo dõi. Script chỉ tính số tiền, không hạch toán và không kiểm tra thời gian phân bổ có phù hợp chính sách kế toán, quy định thuế hay không: hãy để kế toán của bạn quyết định các điểm này.

## Các file

- `cach_sai.py`
- `lich.py`
- `phan_bo.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
