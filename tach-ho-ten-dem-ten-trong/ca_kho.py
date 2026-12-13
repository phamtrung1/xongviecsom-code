"""Bảng ca khó: đáp án viết tay, chạy lại sau mỗi lần sửa quy tắc."""
import unicodedata

from tach_ten import tach_ho_ten

NFD = unicodedata.normalize("NFD", "Nguyễn Thị Hồng Nhung")
CA = [                                    # (ô gốc, họ, tên đệm, tên, ghi chú)
    ("Nguyễn Văn An", "Nguyễn", "Văn", "An", ""),
    ("Trần Thị Minh Thư", "Trần", "Thị Minh", "Thư", ""),
    ("Đặng Thị Ngọc Bích Hằng", "Đặng", "Thị Ngọc Bích", "Hằng", ""),
    ("Phạm Hà", "Phạm", "", "Hà", ""),
    ("Âu Dương Thị Lan", "Âu Dương", "Thị", "Lan", ""),
    ("Tôn Thất Minh Quân", "Tôn Thất", "Minh", "Quân", ""),
    ("  vũ   đức  anh ", "Vũ", "Đức", "Anh", ""),
    ("HOÀNG MINH TRÍ", "Hoàng", "Minh", "Trí", ""),
    (NFD, "Nguyễn", "Thị Hồng", "Nhung", ""),
    ("Bùi Văn Hải", "Bùi", "Văn", "Hải", ""),
    ("Nguyễn Văn An 2", "", "", "", "Có số hoặc ký tự lạ"),
    ("Linh", "", "", "", "Chỉ có một chữ"),
]

dung = 0
for i, (goc, *can) in enumerate(CA, 1):
    ra = list(tach_ho_ten(goc))
    ok = ra == can
    dung += ok
    nhan = " | ".join(x for x in ra[:3] if x) or ra[3]
    print(f"{i:2d} {'ĐÚNG' if ok else 'SAI '} {goc.strip()[:26]!r:<30} {nhan}"[:80])
print(f"Kết quả: {dung}/{len(CA)} ca đúng")
raise SystemExit(0 if dung == len(CA) else 1)
