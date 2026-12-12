"""Các hàm đọc và kiểm tra một file hóa đơn XML (mẫu đơn giản hóa)."""
import re
import xml.etree.ElementTree as ET
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

KY = (2026, 10)                       # kỳ đang lập bảng kê: tháng 10/2026
MST_CONG_TY = "0999000001"            # mã số thuế (giả lập) của công ty mua
CAC_THUE_SUAT = (0, 5, 8, 10)
MST_MAU = re.compile(r"^\d{10}(-\d{3})?$")


def so_vn(n):
    """1250000 -> '1.250.000' (dấu chấm phân cách hàng nghìn)."""
    return f"{int(n):,}".replace(",", ".")


def doc_tien(chuoi):
    """'1250000' hoặc '1250000.00' -> 1250000 (đồng, số nguyên)."""
    if chuoi is None or not chuoi.strip():
        raise ValueError("ô tiền bị trống")
    try:
        so = Decimal(chuoi.strip())
    except InvalidOperation:
        raise ValueError(f"không đọc được số tiền {chuoi!r}") from None
    return int(so.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def tinh_thue(thanh_tien, thue_suat):
    """Tiền thuế = thành tiền x thuế suất, làm tròn nửa đồng lên."""
    so = Decimal(thanh_tien) * thue_suat / 100
    return int(so.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def lay(goc, duong_dan):
    """Lấy chữ trong một thẻ; thiếu thẻ hoặc thẻ rỗng thì báo lỗi rõ ràng."""
    nut = goc.find(duong_dan)
    if nut is None or not (nut.text or "").strip():
        raise ValueError(f"thiếu thẻ {duong_dan}")
    return nut.text.strip()


def doc_hoa_don(duong_dan):
    """Đọc 1 file -> (thông tin chung, danh sách dòng hàng)."""
    try:
        goc = ET.parse(duong_dan).getroot()
    except ET.ParseError as loi:
        raise ValueError(f"file XML hỏng ({loi})") from None
    hd = {
        "ky_hieu": lay(goc, "TongQuan/KyHieu"),
        "so_hd": lay(goc, "TongQuan/SoHD"),
        "ngay": date.fromisoformat(lay(goc, "TongQuan/NgayLap")),
        "mst_ban": lay(goc, "NguoiBan/MST"),
        "ten_ban": lay(goc, "NguoiBan/Ten"),
        "mst_mua": lay(goc, "NguoiMua/MST"),
        "chua_thue": doc_tien(lay(goc, "TongCong/TienChuaThue")),
        "tien_thue": doc_tien(lay(goc, "TongCong/TienThue")),
        "tong": doc_tien(lay(goc, "TongCong/TongThanhToan")),
        "file_goc": duong_dan.name,
    }
    dong = []
    for nut in goc.findall("DongHang"):
        dong.append({
            "ky_hieu": hd["ky_hieu"], "so_hd": hd["so_hd"],
            "mst_ban": hd["mst_ban"], "file_goc": hd["file_goc"],
            "thanh_tien": doc_tien(lay(nut, "ThanhTien")),
            "thue_suat": int(lay(nut, "ThueSuat")),
            "tien_thue": doc_tien(lay(nut, "TienThue")),
        })
    if not dong:
        raise ValueError("không có dòng hàng nào")
    hd["ghi_chu"] = kiem_tra(hd, dong)
    return hd, dong


def kiem_tra(hd, dong):
    """Trả về danh sách điều cần xem lại (rỗng nghĩa là đạt)."""
    ghi_chu = []
    if (hd["ngay"].year, hd["ngay"].month) != KY:
        ghi_chu.append(f"Ngoài kỳ ({hd['ngay']:%d/%m/%Y})")
    if not MST_MAU.match(hd["mst_ban"]):
        ghi_chu.append(f"MST người bán sai dạng ({hd['mst_ban']})")
    if hd["mst_mua"] != MST_CONG_TY:
        ghi_chu.append("MST người mua không phải công ty mình")
    if sum(d["thanh_tien"] for d in dong) != hd["chua_thue"]:
        ghi_chu.append("Tổng các dòng khác tiền chưa thuế")
    if sum(d["tien_thue"] for d in dong) != hd["tien_thue"]:
        ghi_chu.append("Tổng thuế các dòng khác tiền thuế")
    if hd["chua_thue"] + hd["tien_thue"] != hd["tong"]:
        lech = hd["tong"] - hd["chua_thue"] - hd["tien_thue"]
        ghi_chu.append(f"Tổng thanh toán lệch {so_vn(lech)} đ")
    for d in dong:
        if d["thue_suat"] not in CAC_THUE_SUAT:
            ghi_chu.append(f"Thuế suất lạ {d['thue_suat']}%")
        elif abs(d["tien_thue"] - tinh_thue(d["thanh_tien"], d["thue_suat"])) > 1:
            ghi_chu.append(f"Tiền thuế không khớp thuế suất {d['thue_suat']}%")
    return ghi_chu
