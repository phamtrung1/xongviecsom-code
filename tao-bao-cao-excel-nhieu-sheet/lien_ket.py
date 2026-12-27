"""Các hàm nhỏ để tạo và đọc liên kết nhảy giữa các sheet trong Excel."""
import re

from openpyxl.worksheet.hyperlink import Hyperlink

KY_TU_CAM = re.compile(r"[\[\]:*?/\\]")
DIA_CHI = re.compile(r"^'((?:[^']|'')+)'!([A-Z]+[0-9]+)$")


def ten_hop_le(ten):
    """Trả về lý do nếu tên sheet không hợp lệ, hợp lệ thì trả về chuỗi rỗng."""
    if not ten or len(ten) > 31:
        return "để trống hoặc dài quá 31 ký tự"
    if KY_TU_CAM.search(ten):
        return "chứa ký tự cấm [ ] : * ? / \\"
    if ten.startswith("'") or ten.endswith("'"):
        return "bắt đầu hoặc kết thúc bằng dấu nháy đơn"
    return ""


def dia_chi(ten_sheet, o="A1"):
    """Địa chỉ đích: 'Tên sheet'!A1, nháy đơn trong tên được gấp đôi."""
    return "'" + ten_sheet.replace("'", "''") + "'!" + o


def tach_dia_chi(vi_tri):
    """Tách 'Tên sheet'!A1 thành (tên sheet, ô). Sai dạng thì trả về None."""
    kq = DIA_CHI.match(vi_tri or "")
    return (kq.group(1).replace("''", "'"), kq.group(2)) if kq else None


def dat_lien_ket(o, ten_sheet, hien_thi, vi_tri="A1"):
    """Gắn liên kết nội bộ vào ô o, bấm vào sẽ nhảy tới ten_sheet."""
    ly_do = ten_hop_le(ten_sheet)
    if ly_do:
        raise ValueError(f"Tên sheet '{ten_sheet}' {ly_do}")
    o.value = hien_thi
    o.hyperlink = Hyperlink(ref=o.coordinate, display=hien_thi,
                            location=dia_chi(ten_sheet, vi_tri))
    o.style = "Hyperlink"
