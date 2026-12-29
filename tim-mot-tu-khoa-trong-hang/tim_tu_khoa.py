"""Tìm một từ khóa trong mọi file Word, PDF, Excel của một thư mục.

Cách dùng:  python tim_tu_khoa.py "Phúc Thịnh"
            python tim_tu_khoa.py "phuc thinh" --khong-dau --xuat kq.xlsx
"""
import argparse
import unicodedata
from collections import Counter
from pathlib import Path

from doc_file import DINH_DANG_CU, DOC_FILE, LOAI, KhongCoChu
from xuat_excel import ghi_ket_qua


def chuan_hoa(chu):
    """Dựng dấu về một kiểu (NFC), gộp khoảng trắng, xuống dòng."""
    return " ".join(unicodedata.normalize("NFC", chu).split())


def khoa(chu, bo_dau=False):
    """Khóa để so sánh: chữ thường, có thể bỏ dấu; giữ nguyên độ dài."""
    ra = []
    for ky_tu in chu:
        k = ky_tu.casefold()
        if len(k) != 1:                 # vài ký tự hiếm đổi độ dài: bỏ qua
            k = ky_tu
        if bo_dau:
            k = "d" if k == "đ" else unicodedata.normalize("NFD", k)[0]
        ra.append(k)
    return "".join(ra)


def tim_trong(chu, can_tim, bo_dau):
    """Trả về (số lần gặp, đoạn trích quanh lần gặp đầu tiên)."""
    hien = chuan_hoa(chu)
    noi = khoa(hien, bo_dau)
    i = noi.find(can_tim)
    if i < 0:
        return 0, ""
    dau = hien.rfind(" ", 0, max(0, i - 25)) + 1     # cắt ở chỗ hết chữ
    cuoi = hien.find(" ", i + len(can_tim) + 25)
    cuoi = len(hien) if cuoi < 0 else cuoi
    trich = ("…" if dau else "") + hien[dau:cuoi] \
        + ("…" if cuoi < len(hien) else "")
    return noi.count(can_tim), trich


ap = argparse.ArgumentParser()
ap.add_argument("tu_khoa")
ap.add_argument("--thu-muc", default="kho_tai_lieu")
ap.add_argument("--khong-dau", action="store_true")
ap.add_argument("--xuat", default="ket_qua_tim_kiem.xlsx")
a = ap.parse_args()

goc = Path(a.thu_muc)
can_tim = khoa(chuan_hoa(a.tu_khoa), a.khong_dau)
tim_thay = {}                           # file -> [(vị trí, số lần, trích)]
can_xem = []                            # (file, lý do) cần người xem tay
da_doc = Counter()
for p in sorted(goc.rglob("*")):
    if not p.is_file() or p.name.startswith("~$"):  # bỏ file tạm của Office
        continue
    ten, duoi = p.relative_to(goc).as_posix(), p.suffix.lower()
    if duoi in DINH_DANG_CU:
        can_xem.append((ten, DINH_DANG_CU[duoi] + ": lưu lại bản mới"))
        continue
    if duoi not in DOC_FILE:
        continue
    try:
        for vi_tri, chu in DOC_FILE[duoi](p):
            so_lan, trich = tim_trong(chu, can_tim, a.khong_dau)
            if so_lan:
                tim_thay.setdefault(ten, []).append((vi_tri, so_lan, trich))
        da_doc[duoi] += 1
    except KhongCoChu as loi:
        can_xem.append((ten, str(loi)))
    except Exception as loi:            # file hỏng, có mật khẩu...
        can_xem.append((ten, f"Không mở được ({type(loi).__name__})"))

kieu = "không phân biệt dấu" if a.khong_dau else "có dấu, không phân biệt hoa"
print(f"Từ khóa: \"{a.tu_khoa}\" ({kieu})")
print(f"Đã đọc {sum(da_doc.values())} file: "
      + ", ".join(f"{da_doc[d]} {LOAI[d]}" for d in DOC_FILE))
theo_loai = Counter(LOAI[Path(f).suffix] for f in tim_thay)
so_cho = sum(n for ds in tim_thay.values() for _, n, _ in ds)
print(f"Tìm thấy trong {len(tim_thay)} file ({so_cho} chỗ): "
      + ", ".join(f"{theo_loai[LOAI[d]]} {LOAI[d]}" for d in DOC_FILE))
print(f"Cần xem tay {len(can_xem)} file:")
for ten, ly_do in can_xem:
    print(f"  {ten:<36} {ly_do}")
ghi_ket_qua(a.xuat, goc, tim_thay, can_xem)
print(f"Đã ghi {a.xuat}: 3 sheet, bấm vào tên file để mở")
