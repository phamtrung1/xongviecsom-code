# Đối chiếu sao kê ngân hàng với sổ chi tiết bằng Python, tự tìm giao dịch lệch

▶ Video hướng dẫn: https://youtu.be/XXmMyqZjv0c

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Dữ liệu sao kê và sổ chi tiết là dữ liệu tổng hợp của công ty giả định, không phải định dạng xuất của một ngân hàng cụ thể: hãy đổi tên cột, định dạng ngày và từ khóa phí cho khớp với file của bạn. Kết quả chỉ là gợi ý đối chiếu; việc hạch toán chênh lệch cần theo chế độ kế toán công ty đang áp dụng.

## Các file

- `bay_ngay.py`
- `doc_du_lieu.py`
- `doc_mac_dinh.py`
- `doi_chieu.py`
- `khop_chinh_xac.py`
- `tao_du_lieu.py`
- `xuat_cho_video.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
