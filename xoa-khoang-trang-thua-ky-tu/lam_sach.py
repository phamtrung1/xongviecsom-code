"""Quét và làm sạch ô chữ trong file Excel: khoảng trắng thừa, ký tự ẩn,
xuống dòng. Không sửa file gốc, ghi file mới kèm sheet nhật ký thay đổi.

Dùng:  python lam_sach.py [file.xlsx] [--cot TÊN ...] [--giu-xuong-dong]
"""
import argparse
import re
import sys
import textwrap
import unicodedata
from collections import Counter

import pandas as pd

NBSP = "\N{NO-BREAK SPACE}"
NHAN = ["Khoảng trắng đầu/cuối", "Nhiều khoảng trắng liền nhau",
        "Khoảng trắng lạ (NBSP...)", "Ký tự ẩn", "Xuống dòng trong ô",
        "Dấu tab", "Unicode tổ hợp (NFD)", "Ô trống giả"]


def lam_sach_o(s, giu_xuong_dong=False):
    """Đưa một ô chữ về dạng gọn: NFC, bỏ ký tự ẩn, gộp khoảng trắng."""
    s = unicodedata.normalize("NFC", s)
    ra = []
    for ch in s:
        loai = unicodedata.category(ch)
        if ch == "\t" or loai == "Zs":
            ra.append(" ")                    # mọi loại cách -> cách thường
        elif ch in "\r\n" or loai in ("Zl", "Zp"):
            ra.append("\n")
        elif loai in ("Cf", "Cc"):
            continue                          # ký tự ẩn, ký tự điều khiển
        else:
            ra.append(ch)
    dong = [" ".join(d.split()) for d in "".join(ra).split("\n")]
    if giu_xuong_dong:
        return "\n".join(d for d in dong if d)
    return " ".join(dong).strip()


def phan_loai(s):
    """Trả về danh sách nhãn lỗi của một ô chữ (có thể nhiều nhãn)."""
    nhan = []
    if s != s.strip() and s.strip():
        nhan.append(NHAN[0])
    if re.search("[ \t" + NBSP + "]{2,}", s.strip()):
        nhan.append(NHAN[1])
    if any(unicodedata.category(c) in ("Zs", "Zl", "Zp") and c != " "
           for c in s):
        nhan.append(NHAN[2])
    if any(unicodedata.category(c) == "Cf" for c in s):
        nhan.append(NHAN[3])
    if "\n" in s or "\r" in s:
        nhan.append(NHAN[4])
    if "\t" in s:
        nhan.append(NHAN[5])
    if s != unicodedata.normalize("NFC", s):
        nhan.append(NHAN[6])
    if lam_sach_o(s) == "":
        nhan.append(NHAN[7])
    return nhan


def ky_tu_la(s):
    """Các ký tự vô hình hoặc khoảng trắng không phải dấu cách thường."""
    return [c for c in s if c != " " and (
        unicodedata.category(c) in ("Zs", "Zl", "Zp", "Cf", "Cc"))]


def hien(s):
    """Hiện ký tự vô hình thành ký hiệu nhìn thấy được (cho hình minh họa)."""
    kyhieu = {" ": "·", NBSP: "⍽", "\t": "→", "\n": "↵", "\r": "↵",
              "\N{ZERO WIDTH SPACE}": "[ZW]",
              "\N{LEFT-TO-RIGHT MARK}": "[LR]",
              "\N{ZERO WIDTH NO-BREAK SPACE}": "[BOM]"}
    return "".join(kyhieu.get(c, c) for c in s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", default="khach_hang_tu_phan_mem.xlsx")
    ap.add_argument("--cot", nargs="*", help="chỉ làm sạch các cột này")
    ap.add_argument("--giu-xuong-dong", action="store_true")
    ap.add_argument("--ra", default=None)
    a = ap.parse_args()

    goc = pd.read_excel(a.file)
    cot_chon = a.cot or list(goc.columns)
    sai = [c for c in cot_chon if c not in goc.columns]
    if sai:
        print(f"LỖI: không có cột {sai[0]!r} trong file.")
        print("Các cột hiện có:")
        print(textwrap.fill(", ".join(goc.columns), width=76,
                            initial_indent="  ", subsequent_indent="  "))
        sys.exit(1)

    print(f"Đọc {a.file}: {len(goc)} dòng x {len(goc.columns)} cột")
    la_chu = goc.map(lambda v: isinstance(v, str))
    print(f"Ô chữ: {int(la_chu.sum().sum())} · ô khác (số, ngày, trống): "
          f"{int((~la_chu).sum().sum())}")

    # 1) Quét: đếm từng loại lỗi, theo từng cột
    dem_nhan, dem_cot, dem_ky = Counter(), Counter(), Counter()
    o_loi = 0
    for cot in cot_chon:
        for v in goc[cot]:
            if not isinstance(v, str):
                continue
            for n in phan_loai(v):
                dem_nhan[n] += 1
            if v != lam_sach_o(v, a.giu_xuong_dong):
                o_loi += 1
                dem_cot[cot] += 1
            for c in set(ky_tu_la(v)):
                dem_ky[c] += 1
    print(f"Ô cần sửa: {o_loi} ô, trên {len(dem_cot)} cột")
    for n in NHAN:
        print(f"  {n:<30}{dem_nhan[n]:>4} ô")
    print("Ký tự lạ tìm thấy (mã Unicode, tên, số ô chứa):")
    for c, so in dem_ky.most_common():
        ten = {"\n": "LINE FEED", "\r": "CARRIAGE RETURN",
               "\t": "TAB"}.get(c) or unicodedata.name(c)
        print(f"  U+{ord(c):04X} {ten:<22}{so:>4} ô")

    # 2) Làm sạch trên bản sao, file gốc giữ nguyên
    sach = goc.copy()
    nhat_ky = []
    for cot in cot_chon:
        for i, v in goc[cot].items():
            if not isinstance(v, str):
                continue
            moi = lam_sach_o(v, a.giu_xuong_dong)
            if moi == "":
                moi = None                      # ô trống giả -> ô trống thật
            if moi != v:
                sach.at[i, cot] = moi
                nhat_ky.append({"Dòng": i + 2, "Cột": cot,
                                "Trước": hien(v),
                                "Sau": hien(moi) if moi else "(ô trống)"})
    print(f"Đã sửa {len(nhat_ky)} ô. Số dòng, số cột: không đổi "
          f"({len(sach)} x {len(sach.columns)})")

    con_dong = sum(isinstance(v, str) and "\n" in v
                   for v in sach.to_numpy().ravel())
    print(f"Ô còn xuống dòng sau khi sửa: {con_dong}")

    # 3) Tự kiểm tra: ô số, ngày không bị đụng tới
    so_o_so = goc.select_dtypes(include=["number", "datetime"]).columns
    for c in so_o_so:
        assert goc[c].equals(sach[c]), f"cột {c} bị đổi ngoài ý muốn"
    print("Kiểm tra: cột số và cột ngày giữ nguyên:",
          ", ".join(so_o_so))

    # 4) Hậu quả thật: so khớp mã khách hàng trước và sau khi làm sạch
    if "Mã KH" in cot_chon:
        don = pd.read_csv("don_hang.csv")
        for ten, bang in (("Trước", goc), ("Sau  ", sach)):
            ma = set(bang["Mã KH"].dropna())
            khong_khop = int((~don["Mã KH"].isin(ma)).sum())
            print(f"{ten}: {bang['Mã KH'].nunique()} mã khách hàng khác "
                  f"nhau; {khong_khop}/{len(don)} đơn không tra được mã")
        trung = sach["Mã KH"].value_counts()
        trung = trung[trung > 1]
        print(f"Sau làm sạch lộ ra {len(trung)} mã bị nhập 2 lần "
              f"(chưa tự xóa dòng nào)")

    # 5) Ghi file mới
    ra = a.ra or a.file.replace(".xlsx", "_da_sach.xlsx")
    with pd.ExcelWriter(ra) as w:
        sach.to_excel(w, sheet_name="Dữ liệu sạch", index=False)
        pd.DataFrame(nhat_ky).to_excel(w, sheet_name="Nhật ký", index=False)
    print(f"Đã ghi {ra}")
    print(f"  sheet Dữ liệu sạch, sheet Nhật ký ({len(nhat_ky)} dòng)")


if __name__ == "__main__":
    main()
