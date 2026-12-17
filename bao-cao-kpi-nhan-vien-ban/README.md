# Báo cáo KPI Excel bằng Python: % hoàn thành chỉ tiêu và xếp hạng nhân viên

▶ Video hướng dẫn: https://youtu.be/oWA7vpM05dA

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Mọi quy tắc KPI (trạng thái đơn được tính, trọng số doanh số và khách mới, trần 120%, ngưỡng xếp loại A, B, C, D) nằm trong file quy_tac.py và chỉ là VÍ DỤ của một công ty giả định: hãy sửa theo quy chế lương thưởng, KPI mà công ty bạn đang áp dụng. File Excel xuất ra chứa giá trị đã tính sẵn, không chứa công thức: sửa chỉ tiêu trong Excel sẽ không tự tính lại, hãy sửa file chỉ tiêu và chạy lại script.

## Các file

- `bao_cao_kpi.py`
- `quy_tac.py`
- `tao_du_lieu.py`
- `tao_file_loi.py`
- `thu_cach_sai.py`
- `xuat_excel.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
