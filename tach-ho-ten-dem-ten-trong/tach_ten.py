"""Tách họ, tên đệm, tên từ một ô họ tên tiếng Việt."""
import re
import unicodedata

# Họ kép: tự bổ sung theo danh sách nhân sự của bạn (viết thường)
HO_KEP = {"âu dương", "tôn thất"}
MOT_CHU = re.compile(r"^[^\W\d_]+([-'’][^\W\d_]+)*$")  # chỉ chữ cái, nối bằng - hoặc '


def lam_sach(o):
    """Đưa về dạng chuẩn: Unicode NFC, bỏ khoảng trắng thừa, sửa hoa/thường."""
    s = unicodedata.normalize("NFC", str(o or ""))
    s = " ".join(s.split())               # split() cắt cả dấu cách thường lẫn dấu cách cứng
    if s.isupper() or s.islower():        # chỉ sửa khi cả ô cùng hoa hoặc cùng thường
        s = " ".join(w.capitalize() for w in s.split())
    return s


def tach_ho_ten(o):
    """Trả về (họ, tên đệm, tên, ghi chú). Ghi chú rỗng nghĩa là tách được."""
    chu = lam_sach(o).split()
    if not chu:
        return "", "", "", "Ô trống"
    if not all(MOT_CHU.match(c) for c in chu):
        return "", "", "", "Có số hoặc ký tự lạ"
    if len(chu) == 1:
        return "", "", "", "Chỉ có một chữ"
    so_chu_ho = 2 if len(chu) >= 3 and " ".join(chu[:2]).lower() in HO_KEP else 1
    ho = " ".join(chu[:so_chu_ho])
    dem = " ".join(chu[so_chu_ho:-1])     # phần ở giữa, có thể rỗng
    return ho, dem, chu[-1], ""
