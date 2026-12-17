"""Cổng chặn: file nào còn dữ liệu nhạy cảm thì KHÔNG được gửi đi (thoát mã 1)."""
import sys

import pandas as pd

from quy_tac import quet_bang

if len(sys.argv) < 2:
    sys.exit("Cách dùng: python cong_chan.py <file.csv>")
FILE = sys.argv[1]
df = pd.read_csv(FILE, dtype=str, keep_default_na=False)
ds = quet_bang(df)
if ds:
    loai = sorted({d["loai"] for d in ds})
    print(f"CHẶN: {FILE} còn {len(ds)} mục nhạy cảm ({len(loai)} loại).")
    print("Loại còn lại: " + ", ".join(loai))
    print("Che hoặc xóa rồi quét lại trước khi dán vào chatbot.")
    sys.exit(1)
print(f"QUA: {FILE} không còn mục nào theo các quy tắc hiện có.")
print("Lưu ý: qua cổng chưa có nghĩa là hết rủi ro, hãy đọc lại bằng mắt.")
