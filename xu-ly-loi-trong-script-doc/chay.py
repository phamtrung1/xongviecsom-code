"""Chạy một script đúng như gõ lệnh python bình thường. Chỉ rút gọn đường dẫn
thư mục trong thông báo lỗi để vừa màn hình video; nội dung lỗi giữ nguyên."""
import os
import subprocess
import sys

kq = subprocess.run([sys.executable, *sys.argv[1:]],
                    capture_output=True, text=True)
thu_muc = os.getcwd() + os.sep
print((kq.stdout + kq.stderr).replace(thu_muc, "").rstrip())
sys.exit(kq.returncode)
