"""Chuẩn hóa mã NV, họ tên và tìm ảnh theo mã NV."""
import re
import unicodedata
from pathlib import Path

DUOI_ANH = {".png", ".jpg", ".jpeg"}


def chuan_hoa_ma(s) -> str:
    """'nv0012 ', 'NV 0015', 'NV-0023' -> 'NV0012', 'NV0015', 'NV0023'."""
    return re.sub(r"[\s.\-_]", "", str(s)).upper()


def chuan_hoa_ten(s) -> str:
    """Dựng sẵn dấu (NFC) TRƯỚC, rồi bỏ khoảng trắng thừa, viết hoa chữ đầu."""
    s = unicodedata.normalize("NFC", str(s))
    return " ".join(tu.capitalize() for tu in s.split())


def danh_muc_anh(thu_muc) -> dict:
    """{mã NV viết hoa: đường dẫn ảnh}, không phân biệt hoa thường ở đuôi."""
    return {f.stem.upper(): f for f in sorted(Path(thu_muc).iterdir())
            if f.suffix.lower() in DUOI_ANH}
