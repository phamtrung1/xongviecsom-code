# Chuyển công thức Excel sang Python: nhờ AI đổi VLOOKUP, SUMIF, COUNTIF sang pandas

▶ Video hướng dẫn: https://youtu.be/gouLjV2JkeA

## Cách chạy

```bash
pip install pandas openpyxl
python tao_du_lieu.py   # tạo dữ liệu mẫu trước
```

Sau đó chạy các file theo thứ tự trong video.

## Lưu ý

Mã nguồn chạy với Python 3.12, pandas 3.1.1 và openpyxl 3.1.5 (pip install pandas openpyxl). Bản dịch đầu tiên trong video được viết lại để minh họa kiểu code thường gặp khi hỏi AI quá ngắn, không phải câu trả lời nguyên văn của một công cụ AI cụ thể. Vì demo không chạy Excel, giá trị "Excel đã tính" trong file mẫu được tạo bằng file excel_mo_phong.py (mô phỏng VLOOKUP khớp chính xác, COUNTIF, SUMIF); với file thật, hãy chấm theo giá trị chính Excel đã tính và lưu. Bản dịch chỉ xử lý VLOOKUP khớp chính xác, chưa hỗ trợ ký tự đại diện và khớp gần đúng. Đừng dán dữ liệu thật của công ty vào công cụ AI khi chưa được phép.

## Các file

- `ban_da_sua.py`
- `ban_dau.py`
- `doc_cong_thuc.py`
- `excel_mo_phong.py`
- `kiem_tra.py`
- `tao_du_lieu.py`
- `tao_prompt.py`

Dữ liệu trong ví dụ là dữ liệu giả lập, không phải dữ liệu thật của ai.
