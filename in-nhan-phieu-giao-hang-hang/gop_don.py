"""Gộp các file xuất đơn, bỏ dòng trùng, chuẩn hóa SĐT, gom thành từng đơn."""
import json
import re
import sys
import textwrap
from collections import Counter
from pathlib import Path

import pandas as pd

from cau_hinh import COT, MIEN_PHI_TU, PHI_SHIP


def chuan_hoa_sdt(gia_tri):
    """Đưa SĐT di động về dạng 10 chữ số. Trả về (số, cách đã sửa)."""
    s = str(gia_tri).strip()
    if s.endswith(".0"):
        s = s[:-2]                              # ô số bị đọc thành số thực
    so = re.sub(r"[\s.\-()]", "", s)            # bỏ dấu cách, chấm, gạch
    if so.startswith("+84"):
        so, cach = "0" + so[3:], "đổi +84 thành 0"
    elif so.startswith("84") and len(so) == 11:
        so, cach = "0" + so[2:], "đổi 84 thành 0"
    elif len(so) == 9 and so[0] in "35789":
        so, cach = "0" + so, "thêm số 0 bị mất"
    else:
        cach = "giữ nguyên" if so == s else "bỏ dấu cách, dấu chấm"
    if not re.fullmatch(r"0[35789]\d{8}", so):
        raise ValueError(f"SĐT không hợp lệ: {s or '(trống)'}")
    return so, cach


def doc_va_gop(thu_muc="don_hang"):
    """Đọc mọi file .xlsx trong thư mục, gộp lại, bỏ dòng trùng y hệt."""
    bang = []
    for f in sorted(Path(thu_muc).glob("*.xlsx")):
        df = pd.read_excel(f, dtype=str).fillna("")   # đọc tất cả là chữ
        thieu = [c for c in COT if c not in df.columns]
        if thieu:
            co = textwrap.fill(", ".join(df.columns), 74,
                               initial_indent="    ", subsequent_indent="    ")
            sys.exit(f"{f.name}: thiếu cột {', '.join(thieu)}\n"
                     f"  Cột đang có:\n{co}\n"
                     "  Cách sửa: đổi tên cột trong file,\n"
                     "  hoặc sửa bảng COT trong cau_hinh.py")
        bang.append(df)
        print(f"  {f.name}: {len(df)} dòng")
    tat_ca = pd.concat(bang, ignore_index=True)
    sach = tat_ca.drop_duplicates(subset=list(COT))
    return len(tat_ca), sach[list(COT)].rename(columns=COT)


def gom_don(df):
    """Mỗi mã đơn thành một đơn: thông tin người nhận, danh sách hàng, tiền."""
    df = df.assign(sl=df["sl"].astype(int), gia=df["gia"].astype(int))
    cac_don = []
    for ma, g in df.groupby("ma", sort=True):
        d = g.iloc[0][["ma", "ten", "dia_chi", "tt", "ghi_chu"]].to_dict()
        d["loi"] = [f"cột {c} khác nhau giữa các dòng"
                    for c in ("ten", "sdt", "dia_chi", "tt") if g[c].nunique() > 1]
        try:
            d["sdt"], d["cach_sua"] = chuan_hoa_sdt(g["sdt"].iloc[0])
        except ValueError as e:
            d["sdt"], d["cach_sua"] = "", "lỗi"
            d["loi"].append(str(e))
        if not d["dia_chi"].strip():
            d["loi"].append("thiếu địa chỉ")
        d["hang"] = [(int(sl), sp) for sl, sp in zip(g["sl"], g["sp"])]
        d["tien_hang"] = int((g["sl"] * g["gia"]).sum())
        d["ship"] = 0 if d["tien_hang"] >= MIEN_PHI_TU else PHI_SHIP
        d["thu_ho"] = d["tien_hang"] + d["ship"] if d["tt"] == "COD" else 0
        cac_don.append(d)
    return cac_don


if __name__ == "__main__":
    print("Đọc thư mục don_hang:")
    tong, dong = doc_va_gop()
    print(f"Gộp: {tong} dòng, bỏ {tong - len(dong)} dòng trùng "
          f"-> còn {len(dong)} dòng")
    cac_don = gom_don(dong)
    print(f"Gom theo mã đơn: {len(cac_don)} đơn")
    print("Số điện thoại:")
    dem = Counter(d["cach_sua"] for d in cac_don).most_common()
    for cach, n in dem:
        print(f"  {cach:<22}: {n} đơn")
    sua = sum(n for c, n in dem if c not in ("giữ nguyên", "lỗi"))
    print(f"  => tự sửa {sua} đơn, từ chối {dict(dem).get('lỗi', 0)} đơn")
    Path("sdt.json").write_text(json.dumps(
        [{"label": c, "value": n} for c, n in dem], ensure_ascii=False),
        encoding="utf-8")                       # dữ liệu cho biểu đồ
    loi = [d for d in cac_don if d["loi"]]
    print(f"Cần xem lại trước khi in: {len(loi)} đơn")
    for d in loi:
        print(f"  {d['ma']}: {'; '.join(d['loi'])}")
