# Bảo mật dữ liệu khi dùng AI: dữ liệu nào không nên dán vào chatbot, che bằng Python

▶ Video hướng dẫn: https://youtu.be/ZziSPo-IoRk

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12 và pandas 3.1.1 (pip install pandas). Toàn bộ dữ liệu là dữ liệu tổng hợp tạo bằng seed cố định: tên, số điện thoại, email, CCCD, số tài khoản, khóa API đều là giả. Các quy tắc phát hiện trong quy_tac.py chỉ là ví dụ, không bắt được mọi loại dữ liệu nhạy cảm (đặc biệt là tên người, địa chỉ, nội dung hợp đồng), nên luôn đọc lại bằng mắt trước khi gửi. Video không phải tư vấn pháp lý; hãy làm theo quy định bảo vệ dữ liệu của công ty bạn và chính sách dữ liệu của công cụ AI bạn đang dùng.

## Các file

- `an_danh.py`
- `cong_chan.py`
- `quet.py`
- `quy_tac.py`
- `tao_du_lieu.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
