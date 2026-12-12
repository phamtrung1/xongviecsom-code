"""Các hàm chuẩn hóa họ tên, số điện thoại, địa chỉ tiếng Việt.
Mỗi hàm trả về: giá trị mới, danh sách lý do đã sửa, danh sách cảnh báo."""
import re
import unicodedata as ud

import quy_tac as qt

# 5 dấu thanh ở dạng tách rời: huyền, sắc, hỏi, ngã, nặng
DAU_THANH = [chr(m) for m in (0x300, 0x301, 0x309, 0x303, 0x323)]


def trong(o):
    return o is None or (isinstance(o, float) and o != o) or not str(o).strip()


def khong_dau(chu):
    chu = ud.normalize("NFD", chu.replace("đ", "d").replace("Đ", "D"))
    return "".join(k for k in chu if ud.category(k) != "Mn")


def dat_dau(tu):
    """Thống nhất kiểu đặt dấu cho vần oa, oe, uy cuối chữ: hoà -> hòa."""
    tach = ud.normalize("NFD", tu)
    dau = [k for k in tach if k in DAU_THANH]
    goc = ud.normalize("NFC", "".join(k for k in tach if k not in DAU_THANH))
    m = re.fullmatch(r"(.*?)(oa|oe|uy)", goc)
    if len(dau) != 1 or not m or m.group(1).endswith("q"):
        return tu
    vi_tri = len(m.group(1)) + (0 if qt.KIEU_DAU == "cu" else 1)
    chu = list(goc)
    chu[vi_tri] = ud.normalize("NFC", chu[vi_tri] + dau[0])
    return "".join(chu)


def viet_hoa_tu(tu):
    if any(k.isdigit() for k in tu):            # số nhà 12/4a -> 12/4A
        return tu.upper()
    tu = dat_dau(tu.lower())
    return tu[:1].upper() + tu[1:]


# ------------------------------------------------------------------ họ tên
def chuan_ten(goc):
    if trong(goc):
        return "", "", [], ["Thiếu họ tên"]
    s, ly_do, canh_bao = str(goc), [], []
    if not ud.is_normalized("NFC", s):
        ly_do.append("Unicode tổ hợp")
        s = ud.normalize("NFC", s)
    if " ".join(s.split()) != s:
        ly_do.append("Thừa dấu cách")
    sach = re.sub(r"[^\w\s]", " ", s)            # bỏ dấu chấm, phẩy...
    if sach.split() != s.split():
        ly_do.append("Ký tự lạ")
    if re.search(r"[\d_]", sach):                # "Lê Văn Nam 2"
        ly_do.append("Bỏ chữ số")
        canh_bao.append("Tên có chữ số")
        sach = re.sub(r"[\d_]", " ", sach)
    tu = sach.split()
    xung_ho = ""
    if len(tu) >= 3 and tu[0].lower() in qt.XUNG_HO:
        xung_ho = tu.pop(0)
        ly_do.append("Bỏ xưng hô")
    moi = [viet_hoa_tu(t) for t in tu]
    if [t.lower() for t in moi] != [t.lower() for t in tu]:
        ly_do.append("Kiểu đặt dấu")
    if [t[:1].upper() + t[1:].lower() for t in tu] != [t for t in tu]:
        ly_do.append("Viết hoa, thường")
    if len(moi) < 2:
        canh_bao.append("Họ tên chỉ có 1 chữ")
    return " ".join(moi), xung_ho, ly_do, canh_bao


def tach_ho_ten(ten):
    """'Tôn Nữ Minh Thư' -> ('Tôn Nữ', 'Minh', 'Thư')."""
    tu = ten.split()
    so_chu_ho = 2 if " ".join(tu[:2]).lower() in qt.HO_KEP else 1
    if len(tu) <= so_chu_ho:
        return ten, "", ""
    return " ".join(tu[:so_chu_ho]), " ".join(tu[so_chu_ho:-1]), tu[-1]


# ------------------------------------------------------------ điện thoại
def mot_so(phan, ly_do):
    so = re.sub(r"\D", "", phan)
    if so != phan.strip():
        ly_do.add("Bỏ dấu cách, chấm")
    if so.startswith("0084"):
        so = "0" + so[4:]
        ly_do.add("Đổi mã +84")
    elif so.startswith("84") and len(so) in (11, 12):
        so = "0" + so[2:].removeprefix("0")      # +84 (0) 912... cũng được
        ly_do.add("Đổi mã +84")
    elif len(so) in (9, 10) and not so.startswith("0"):
        so = "0" + so                            # Excel làm mất số 0 đầu
        ly_do.add("Thêm số 0 đầu")
    if len(so) == 11 and so[:4] in qt.DOI_DAU_SO_CU:
        so = qt.DOI_DAU_SO_CU[so[:4]] + so[4:]
        ly_do.add("Đổi đầu số 11 số")
    if len(so) == 10 and so.startswith(qt.DAU_SO_DI_DONG):
        return so, "di động"
    if len(so) == 11 and so.startswith(qt.DAU_SO_CO_DINH):
        return so, "cố định"
    return so, "không hợp lệ"


def chuan_sdt(goc):
    """Trả về: số chính, số phụ, loại số, lý do, cảnh báo."""
    if trong(goc):
        return "", "", "trống", [], ["Thiếu số điện thoại"]
    ly_do, canh_bao, so_tot = set(), [], []
    for phan in re.split(r"\s*[/;]\s*|\s+-\s+|\s+hoặc\s+", str(goc)):
        if not phan.strip():
            continue
        so, loai = mot_so(phan, ly_do)
        if loai == "không hợp lệ":
            canh_bao.append(f"Số không hợp lệ: {phan.strip()}")
        else:
            so_tot.append((so, loai))
    if len(so_tot) > 1:
        ly_do.add("Tách 2 số")
    if not so_tot:
        return "", "", "không hợp lệ", sorted(ly_do), canh_bao
    phu = ", ".join(s for s, _ in so_tot[1:])
    return so_tot[0][0], phu, so_tot[0][1], sorted(ly_do), canh_bao


# --------------------------------------------------------------- địa chỉ
def khoa_tinh(phan):
    k = re.sub(r"[^a-z]", "", khong_dau(phan).lower())
    for dau in ("thanhpho", "tp", "tinh"):
        if k.startswith(dau) and k[len(dau):]:
            k = k[len(dau):]
            break
    return k


def chuan_dia_chi(goc):
    """Trả về: địa chỉ chuẩn, tỉnh/thành, lý do, cảnh báo."""
    if trong(goc):
        return "", "", [], ["Thiếu địa chỉ"]
    s, ly_do, canh_bao = str(goc), [], []
    if not ud.is_normalized("NFC", s):
        ly_do.append("Unicode tổ hợp")
        s = ud.normalize("NFC", s)
    phan = [" ".join(p.split()) for p in re.split(r"[,;]", s) if p.strip()]
    if ", ".join(phan) != s:
        ly_do.append("Dấu phẩy, dấu cách")
    tinh, cuoi, khoa = "", None, khoa_tinh(phan[-1])
    if khoa in qt.TINH_THANH:                    # phần cuối là tỉnh, thành
        tinh = cuoi = qt.TINH_THANH[khoa]
        if phan[-1] != tinh:
            ly_do.append("Tên tỉnh, thành")
    elif khoa in qt.VIET_TAT_MO_HO:              # giữ nguyên, hỏi người
        cuoi = phan[-1]
        canh_bao.append(f"Viết tắt mơ hồ “{cuoi}”: "
                        + qt.VIET_TAT_MO_HO[khoa])
    else:
        canh_bao.append("Không rõ tỉnh, thành")
    moi = []
    for p in phan if cuoi is None else phan[:-1]:
        for mau, thay in qt.VIET_TAT:
            p2 = re.sub(mau, thay, p, flags=re.IGNORECASE)
            if p2 != p:
                ly_do.append("Viết tắt")
                p = p2
                break
        p2 = " ".join(viet_hoa_tu(t) for t in p.split())
        if p2 != p:
            ly_do.append("Viết hoa, thường")
        moi.append(p2)
    if cuoi is not None:
        moi.append(cuoi)
    return ", ".join(moi), tinh, sorted(set(ly_do)), canh_bao
