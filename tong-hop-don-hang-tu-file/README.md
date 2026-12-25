# Báo cáo đơn hàng Shopee bằng Python: gộp file xuất, tính lãi lỗ ra Excel

▶ Video hướng dẫn: https://youtu.be/rWz7a_wsVcM

## Cách chạy

```bash
pip install pandas openpyxl
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Tên cột và nhãn trạng thái trong dữ liệu mẫu là minh họa, không phải mẫu xuất chính thức của Shopee hay sàn nào: hãy thêm tên cột trong file thật của bạn vào bảng TEN_COT và TRANG_THAI trong lam_sach.py. Tỷ lệ phí sàn và phí trả hàng trong gia_dinh.py là số GIẢ ĐỊNH: hãy thay bằng biểu phí chính thức của sàn và đối chiếu với số tiền thực nhận trong phần đối soát, thanh toán của shop. Kết quả là lợi nhuận gộp, chưa gồm quảng cáo, đóng gói, nhân công và thuế.

## Các file

- `gia_dinh.py`
- `lam_sach.py`
- `tao_du_lieu_mau.py`
- `tao_file_loi.py`
- `tinh_lai_lo.py`
- `tong_hop_don_hang.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
