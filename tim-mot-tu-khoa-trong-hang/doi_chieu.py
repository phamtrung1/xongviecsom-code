"""Đối chiếu file kết quả với đáp án đã cài lúc tạo dữ liệu (dap_an.json)."""
import json
import sys

from openpyxl import load_workbook

dap_an = json.load(open("dap_an.json"))
NHOM = [("Nhắc \"Phúc Thịnh\" trong phần chữ",
         {"lien", "tach", "hoa", "xuong_dong", "nfd"}),
        ("Chỉ có \"Phúc Thịnh Phát\"", {"phat"}),
        ("Gõ không dấu \"Phuc Thinh\"", {"khong_dau"}),
        ("Bản scan có nhắc Phúc Thịnh", {"scan_co"})]


def doc_cot_file(ten_file, sheet):
    """Lấy tập tên file ở cột có tiêu đề "File" của một sheet."""
    ws = load_workbook(ten_file)[sheet]
    cot = [o.value for o in ws[1]].index("File")
    return {hang[cot] for hang in ws.iter_rows(min_row=2, values_only=True)}


for ten_file in sys.argv[1:]:
    thay = doc_cot_file(ten_file, "Danh sách file")
    can_xem = doc_cot_file(ten_file, "Cần xem tay")
    print(f"{ten_file}: {len(thay)} file trong danh sách")
    for nhan, kieu in NHOM:
        dung = {f for f, k in dap_an.items() if k in kieu}
        trong_ds = len(dung & thay)
        them = f", {len(dung & can_xem)} ở sheet Cần xem tay" \
            if dung & can_xem else ""
        print(f"  {nhan:<36} {trong_ds:>2} / {len(dung)}{them}")
    la = thay - set(dap_an)
    print(f"  File không nhắc gì mà vẫn bị liệt kê  {len(la):>2}")
