"""Ghép quy tắc + ví dụ + vài dòng mẫu thành ĐỀ BÀI gửi cho trợ lý AI.
Chỉ dùng dòng mẫu giả lập hoặc đã che thông tin thật. Ghi: de_bai_cho_ai.txt"""
import textwrap

import pandas as pd

from quy_tac import COT, DANH_MUC_TINH, QUY_TAC, VI_DU

tho = pd.read_csv("khach_hang_tho.csv", dtype=str, keep_default_na=False)
mau = tho.head(3)

dong = ["Bạn viết giúp mình code Python (pandas) làm sạch một file CSV.",
        f"Các cột: {', '.join(COT)}.",
        "Đọc mọi cột dạng chữ (dtype=str).",
        "", "QUY TẮC (làm đúng, không thêm, không đoán):"]
for q in QUY_TAC:
    dong += textwrap.wrap(q, 76, subsequent_indent="    ")
dong += [f"Danh mục Tỉnh/TP: {', '.join(DANH_MUC_TINH)}.", "",
         "VÍ DỤ (đầu vào → mong muốn; None = đưa vào Cần xem):"]
dong += [f"  {h}({v!r}) → {k!r}" for _, h, v, k in VI_DU]
dong += ["", "YÊU CẦU:",
         "- Mỗi quy tắc một hàm nhỏ; tên hàm như trong ví dụ.",
         "- Hàm lam_sach(df) trả về: bảng sạch, bảng bỏ vì trùng,",
         "  bảng cần xem (có cột Lý do), nhật ký ô đã sửa.",
         "- Không xóa dòng nào mà không ghi vào một trong các bảng đó.",
         "", "VÀI DÒNG MẪU (dữ liệu giả lập):"]
for r in mau.values:
    dong += textwrap.wrap(" | ".join(r), 74, initial_indent="  ",
                          subsequent_indent="      ")
open("de_bai_cho_ai.txt", "w", encoding="utf-8").write("\n".join(dong) + "\n")

print("\n".join(dong))
print(f"--- Đã ghi de_bai_cho_ai.txt: {len(dong)} dòng, {len(QUY_TAC)} quy tắc, "
      f"{len(VI_DU)} ví dụ")
