# Tính lợi nhuận bán hàng online từng đơn bằng Python: trừ phí sàn, phí ship, giá vốn

▶ Video hướng dẫn: https://youtu.be/_DW1O1JJnM8

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Shop Nhà Mộc Lam, Sàn Cam, Sàn Xanh và toàn bộ đơn hàng là dữ liệu giả lập tạo bằng seed cố định. Mọi mức phí (hoa hồng, phí thanh toán, phí cố định, bao bì, phí hoàn) nằm trong file phi_mau.py và chỉ là VÍ DỤ, không phải biểu phí của sàn thương mại điện tử nào: hãy thay bằng mức phí trong hợp đồng, trang quản lý shop hoặc bảng đối soát của bạn. Script chưa tính chi phí quảng cáo, lương, mặt bằng và thuế; đơn hoàn được giả định là hàng về kho nguyên vẹn.

## Các file

- `phi_mau.py`
- `tao_du_lieu.py`
- `them_sku_moi.py`
- `thu_ham.py`
- `thu_tang_phi.py`
- `tinh_loi_nhuan.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
