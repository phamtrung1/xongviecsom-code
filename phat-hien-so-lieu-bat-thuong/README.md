# Phát hiện số liệu bất thường trong bảng chi phí Excel bằng Python: chi tăng đột biến

▶ Video hướng dẫn: https://youtu.be/2vnukEH3mNU

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Mọi ngưỡng (6 tháng lịch sử, điểm lệch 3,5, chênh lệch 5 triệu đồng, phiếu gấp 8 lần) nằm trong file quy_tac.py và chỉ là VÍ DỤ chọn cho dữ liệu mẫu của một công ty giả định: hãy chạy thử trên các tháng cũ của đơn vị bạn rồi chỉnh lại. Script chỉ chỉ ra chỗ số liệu lệch khỏi nhịp thường, không kết luận khoản chi đúng hay sai; người kiểm tra vẫn cần đối chiếu chứng từ.

## Các file

- `phat_hien.py`
- `quy_tac.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `thu_cach_sai.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
