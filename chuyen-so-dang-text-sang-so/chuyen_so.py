"""Các hàm chuyển số dạng chữ (text) sang số thật, không đoán bừa."""
import re
from collections import Counter
from decimal import Decimal

TIEN_TE = re.compile(r"vnđ|vnd|đồng|₫|đ", re.IGNORECASE)
CHI_CON_SO = re.compile(r"\d[\d.,]*")
QUY_UOC = {"vn": (".", ","), "us": (",", ".")}   # (dấu nghìn, dấu thập phân)


def tach_dau(chu):
    """Bỏ khoảng trắng lạ, chữ tiền tệ; nhận số âm (350.000) và -350.000."""
    s = TIEN_TE.sub("", chu.replace(chr(160), " ")).strip()  # 160: cách cứng
    am = False
    if s.startswith("(") and s.endswith(")"):
        am, s = True, s[1:-1].strip()
    if s.startswith("-") or s.endswith("-"):
        am, s = True, s.strip("-").strip()
    s = re.sub(r"(?<=\d) (?=\d{3}\b)", "", s)    # 1 250 000 -> 1250000
    return am, s


def bang_chung(s):
    """Ô này cho biết quy ước nào? 'vn', 'us', hoặc None nếu chưa rõ."""
    co_cham, co_phay = "." in s, "," in s
    if co_cham and co_phay:                         # dấu đứng sau = thập phân
        return "vn" if s.rfind(",") > s.rfind(".") else "us"
    dau = "." if co_cham else "," if co_phay else None
    if dau is None:
        return None
    if s.count(dau) >= 2:                           # 1.250.000: dấu nghìn
        return "vn" if dau == "." else "us"
    if len(s.split(dau)[1]) != 3:                   # 12,5: dấu thập phân
        return "vn" if dau == "," else "us"
    return None                                     # 1.250: chưa rõ


def doc_theo(s, quy_uoc):
    """Đọc chuỗi chỉ gồm chữ số và dấu theo một quy ước; sai mẫu -> None."""
    nghin, thap_phan = QUY_UOC[quy_uoc]
    nguyen, _, le = s.partition(thap_phan)
    if nghin in le or thap_phan in le:
        return None
    if nghin in nguyen and not re.fullmatch(
            r"\d{1,3}(" + re.escape(nghin) + r"\d{3})+", nguyen):
        return None                                 # 1.25.000: sai nhóm
    return Decimal(nguyen.replace(nghin, "") + ("." + le if le else ""))


def doc_so(o, quy_uoc):
    """Trả về (số, lý do). Số = None nghĩa là cần người kiểm tra."""
    if o is None or (isinstance(o, float) and o != o) or o == "":
        return None, "ô trống"
    if isinstance(o, (int, float)):
        return Decimal(str(o)), "đã là số"          # ô số thật: giữ nguyên
    am, s = tach_dau(str(o))
    if not CHI_CON_SO.fullmatch(s):
        return None, "không phải số"
    quy_uoc = quy_uoc or bang_chung(s)
    if quy_uoc is None and ("." in s or "," in s):
        return None, "chưa rõ dấu nghìn hay thập phân"
    so = doc_theo(s, quy_uoc or "vn")
    if so is None:
        return None, "sai mẫu số"
    return (-so if am else so), "chữ -> số"


def quyet_dinh(o_cua_cot):
    """Đếm bằng chứng trong cột, chọn quy ước có nhiều phiếu hơn."""
    phieu = Counter()
    for o in o_cua_cot:
        if isinstance(o, str):
            bc = bang_chung(tach_dau(o)[1])
            if bc:
                phieu[bc] += 1
    quy_uoc = phieu.most_common(1)[0][0] if phieu else None
    return quy_uoc, phieu
