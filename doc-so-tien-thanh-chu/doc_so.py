"""Đọc số tiền thành chữ tiếng Việt cho phiếu chi, hóa đơn."""
import re

CHU_SO = ["không", "một", "hai", "ba", "bốn",
          "năm", "sáu", "bảy", "tám", "chín"]
HANG = ["", "nghìn", "triệu", "tỷ"]  # miền Nam: đổi "nghìn" thành "ngàn"
LINH = "linh"                        # miền Nam: đổi thành "lẻ"
TU = "tư"                            # muốn "hai mươi bốn": đổi thành "bốn"


def doc_ba_chu_so(so, day_du):
    """Đọc một nhóm 0–999. day_du=True: đã có nhóm lớn hơn đứng trước."""
    tram, chuc, dv = so // 100, so // 10 % 10, so % 10
    chu = []
    if tram or day_du:
        chu += [CHU_SO[tram], "trăm"]      # nhóm ở giữa: "không trăm"
    if chuc == 0:
        if dv and chu:
            chu.append(LINH)               # 105 → một trăm linh năm
    elif chuc == 1:
        chu.append("mười")                 # 10–19: mười, không "một mươi"
    else:
        chu += [CHU_SO[chuc], "mươi"]      # 20–99: hai mươi, ba mươi...
    if dv == 1 and chuc >= 2:
        chu.append("mốt")                  # 21 → hai mươi mốt
    elif dv == 4 and chuc >= 2:
        chu.append(TU)                     # 24 → hai mươi tư
    elif dv == 5 and chuc >= 1:
        chu.append("lăm")                  # 15 → mười lăm, 25 → hai mươi lăm
    elif dv:
        chu.append(CHU_SO[dv])
    return chu


def doc_so_tien(gia_tri, chan=False):
    """1250000 → "Một triệu hai trăm năm mươi nghìn đồng"."""
    so = kiem_tra_so_tien(gia_tri)
    nhom = []
    while so:                              # tách nhóm 3 chữ số từ phải sang
        nhom.append(so % 1000)
        so //= 1000
    chu = []
    for i in reversed(range(len(nhom))):   # đọc từ nhóm lớn nhất
        if nhom[i] == 0:
            continue                       # nhóm 000: bỏ cả tên hàng
        chu += doc_ba_chu_so(nhom[i], day_du=bool(chu))
        chu.append(HANG[i])
    cau = " ".join(w for w in chu if w) or "không"
    cau += " đồng chẵn" if chan else " đồng"
    return cau[0].upper() + cau[1:]        # viết hoa chữ cái đầu


def kiem_tra_so_tien(gia_tri):
    """Đưa giá trị trong ô Excel về số nguyên đồng, sai thì báo lỗi rõ."""
    if gia_tri is None:
        raise ValueError("ô số tiền đang trống")
    if isinstance(gia_tri, str):           # số lưu dạng chữ: "2.400.000"
        chuoi = gia_tri.strip()
        if not re.fullmatch(r"-?(\d{1,3}(\.\d{3})+|\d+)", chuoi):
            raise ValueError(f"không đọc được số tiền {gia_tri!r}")
        gia_tri = int(chuoi.replace(".", ""))
    if isinstance(gia_tri, bool) or not isinstance(gia_tri, (int, float)):
        raise ValueError(f"không đọc được số tiền {gia_tri!r}")
    if isinstance(gia_tri, float):
        if not gia_tri.is_integer():
            raise ValueError(f"số tiền {dinh_dang(gia_tri)} có phần lẻ")
        gia_tri = int(gia_tri)
    if gia_tri < 0:
        raise ValueError(f"số tiền âm {dinh_dang(gia_tri)}")
    if gia_tri >= 10**12:
        raise ValueError(f"số tiền {dinh_dang(gia_tri)} vượt quá 999 tỷ")
    return gia_tri


def dinh_dang(so):
    """1250000 → "1.250.000", 716666.67 → "716.666,67" (kiểu Việt Nam)."""
    return f"{so:,}".translate(str.maketrans(",.", ".,"))


if __name__ == "__main__":                 # python doc_so.py 1.250.000 105
    import sys
    for x in sys.argv[1:]:
        print(f"{x:>13} → {doc_so_tien(x)}")
