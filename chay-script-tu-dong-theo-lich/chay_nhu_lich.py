"""Chạy một script theo cách trình lập lịch thường làm:
bắt đầu ở một thư mục KHÁC (không phải thư mục dự án), biến môi trường tối thiểu,
không ai nhìn màn hình, chỉ còn lại mã thoát.

Dùng:  python chay_nhu_lich.py ten_script.py [tham số...]
"""
import os
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path


def chay(script, *tham_so):
    """Trả về (mã thoát, stdout, stderr)."""
    script = Path(script).resolve()          # trình lập lịch cần đường dẫn đầy đủ
    with tempfile.TemporaryDirectory() as thu_muc_khac:
        kq = subprocess.run(
            [sys.executable, str(script), *tham_so],
            cwd=thu_muc_khac,                    # nơi bắt đầu chạy: thư mục khác
            env={"PATH": os.defpath, "PYTHONIOENCODING": "utf-8"},
            capture_output=True, text=True, encoding="utf-8")
    return kq.returncode, kq.stdout, kq.stderr


if __name__ == "__main__":
    ten = sys.argv[1]
    print(f"Giả lập lịch chạy: {ten}, bắt đầu ở một thư mục trống khác")
    ma, ra, loi = chay(*sys.argv[1:])
    for dong in ra.splitlines():
        print("  " + dong)
    if loi.strip():
        print("  Dòng cuối của thông báo lỗi:")
        for dong in textwrap.wrap(loi.strip().splitlines()[-1], 74):
            print("    " + dong)
    print(f"Mã thoát: {ma}")
    sys.exit(ma)
