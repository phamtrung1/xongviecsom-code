"""Soạn sẵn lời nhờ AI dịch công thức Excel sang pandas.

Chỉ gửi tên sheet, tên cột, công thức và 3 dòng mẫu đã che tên người,
KHÔNG gửi cả file dữ liệu. Kết quả ghi vào prompt_gui_ai.txt."""
import pandas as pd

from kiem_tra import FILE

ex = pd.read_excel(FILE, sheet_name=None)
cong_thuc = ex.pop("Công thức")
dong = ["Bạn là trợ lý viết code Python. Hãy đổi các công thức Excel dưới",
        f"đây sang pandas. File: {FILE}", "",
        "CÁC SHEET (tên: các cột) VÀ 3 DÒNG MẪU:"]
for ten, bang in ex.items():
    mau = bang.head(3).copy()
    if "Nhân viên" in mau:                       # che tên người trước khi gửi
        mau["Nhân viên"] = [f"Nhân viên {i}" for i in range(1, len(mau) + 1)]
    dong += [f"- {ten}: {', '.join(bang.columns)}"]
    dong += ["    " + " | ".join(map(str, r)) for r in mau.values.tolist()]
dong += ["", "CÔNG THỨC CẦN ĐỔI (viết ở dòng 2, kéo xuống):"]
dong += [f"- {s}, cột {c}: ={f}" for s, c, f in cong_thuc.values.tolist()]
dong += ["", "YÊU CẦU BẮT BUỘC:",
         "1. Giữ đúng cách Excel tính: VLOOKUP lấy dòng khớp ĐẦU TIÊN và",
         "   không phân biệt hoa thường; COUNTIF, SUMIF trả 0 nếu không khớp.",
         "2. Không được làm thay đổi số dòng của sheet Đơn hàng.",
         "3. Mã không tìm thấy thì để trống và in ra số dòng, không tự điền.",
         "4. Nếu Bảng giá có mã lặp, in cảnh báo kèm số dòng.",
         "5. Chỉ dùng pandas, giữ nguyên tên cột tiếng Việt, có chú thích."]
open("prompt_gui_ai.txt", "w", encoding="utf-8").write("\n".join(dong) + "\n")
print("\n".join(dong))
print(f"--> prompt_gui_ai.txt: {len(dong)} dòng, chỉ gửi 3 dòng mẫu mỗi sheet")
