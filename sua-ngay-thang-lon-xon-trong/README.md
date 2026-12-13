# Sửa định dạng ngày Excel bị lộn xộn: dd/mm, mm/dd, chữ và số lẫn lộn bằng Python

▶ Video hướng dẫn: https://youtu.be/0nCi7LCZTp0

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas và openpyxl (pip install pandas openpyxl). Tên thư mục, tên cột ngày và kỳ hợp lệ của sổ nằm ở đầu file sua_ngay.py: hãy sửa cho khớp dữ liệu của bạn. Script quyết định thứ tự ngày/tháng theo từng tệp dựa trên bằng chứng; tệp không đủ bằng chứng sẽ bị đưa sang sheet Cần kiểm tra, khi đó bạn hỏi người gửi rồi chỉ định bằng tham số, ví dụ: python sua_ngay.py hoa_don_bo_sung.xlsx=ngay. Quy tắc phát hiện ô bị Excel đảo ngày-tháng là suy luận từ dấu vết của cả tệp, không phải chắc chắn tuyệt đối: hãy soát vài ô trước khi dùng. Script chưa đọc tên tháng bằng chữ tiếng Anh, chưa hỗ trợ hệ ngày 1904 và chỉ giữ phần ngày, bỏ phần giờ.

## Các file

- `cham_diem.py`
- `sua_ngay.py`
- `tao_du_lieu.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
