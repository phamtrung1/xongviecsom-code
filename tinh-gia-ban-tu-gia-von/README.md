# Tính giá bán từ giá vốn bằng Python: đủ biên lợi nhuận sau phí sàn

▶ Video hướng dẫn: https://youtu.be/omqK1a2JNs4

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl); phần tính tiền dùng decimal và math có sẵn trong Python. Biểu phí trong file phi_san.py (hoa hồng, phí thanh toán, phí dịch vụ và mức trần, phí xử lý đơn, thuế khấu trừ) là VÍ DỤ của hai sàn giả định, không phải biểu phí của sàn thương mại điện tử nào: hãy thay bằng biểu phí hiện hành trong trang dành cho người bán của bạn, và hỏi kế toán về tỷ lệ thuế áp dụng cho hình thức kinh doanh của bạn. Script giả định mỗi đơn có một sản phẩm và chưa tính mã giảm giá, hỗ trợ vận chuyển, quảng cáo hay hoàn hàng.

## Các file

- `cach_sai.py`
- `cong_thuc.py`
- `kiem_tra.py`
- `phi_san.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `tinh_gia.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
