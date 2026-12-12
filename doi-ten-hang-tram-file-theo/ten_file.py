"""Các hàm tạo tên file mới từ một dòng trong danh sách Excel.

Tên mới có dạng: MãNV_HọTênViếtLiền_LoạiGiấyTờ.đuôi
Ví dụ: NV0153_TranThiMyLe_CCCD.pdf
Tên mới chỉ gồm chữ không dấu, chữ số và dấu gạch dưới.
"""
import re
import unicodedata

# Mọi cách gõ loại giấy tờ từng gặp (đã bỏ dấu, viết thường) -> mã ngắn
LOAI_GIAY = {
    "hop dong lao dong": "HDLD", "hop dong": "HDLD", "hdld": "HDLD",
    "can cuoc cong dan": "CCCD", "can cuoc": "CCCD", "cccd": "CCCD",
    "so yeu ly lich": "SYLL", "ly lich": "SYLL",
    "bang tot nghiep": "BANG", "van bang": "BANG",
    "giay kham suc khoe": "GKSK", "kham suc khoe": "GKSK",
    "anh the": "ANH",
}
MAU_MA_NV = re.compile(r"NV\d{4}")


def khong_dau(chu):
    """'Đỗ Mỹ Lệ' -> 'Do My Le' (gõ kiểu nào, NFC hay NFD, cũng ra một kết quả)."""
    chu = unicodedata.normalize("NFD", chu)
    chu = chu.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in chu if unicodedata.category(c) != "Mn")


def khoa(chu):
    """Khóa so sánh: bỏ dấu, viết thường, gộp khoảng trắng."""
    return " ".join(khong_dau(str(chu)).lower().split())


def viet_lien(ho_ten):
    """'  trần thị  mỹ LỆ ' -> 'TranThiMyLe'. Ký tự lạ (/, :, ?...) bị bỏ."""
    cac_tu = re.split(r"[^0-9A-Za-z]+", khong_dau(ho_ten))
    return "".join(t[:1].upper() + t[1:].lower() for t in cac_tu if t)


def ma_loai(loai):
    """'Căn cước' -> 'CCCD'; loại chưa có trong bảng tra -> None."""
    return LOAI_GIAY.get(khoa(loai))


def tao_ten_moi(ma_nv, ho_ten, loai, duoi):
    """Trả về (tên mới, lý do lỗi). Có lỗi thì tên mới là None."""
    ma_nv = str(ma_nv or "").strip().upper()
    if not MAU_MA_NV.fullmatch(ma_nv):
        return None, "Thiếu hoặc sai Mã NV"
    ten = viet_lien(str(ho_ten or ""))
    if not ten:
        return None, "Thiếu họ tên"
    ma = ma_loai(loai or "")
    if ma is None:
        return None, f"Loại giấy tờ lạ: {loai}"
    return f"{ma_nv}_{ten}_{ma}{duoi.lower()}", None
