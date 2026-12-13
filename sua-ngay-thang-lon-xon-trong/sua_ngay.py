"""Gộp sổ hóa đơn từ nhiều tệp, đưa cột ngày lộn xộn về ngày thật.
Không đoán: thứ tự ngày/tháng xác định theo TỪNG TỆP bằng bằng chứng,
ô nào không chắc thì chuyển sang sheet "Cần kiểm tra".
Cách dùng: python sua_ngay.py [ten_tep=ngay|thang ...]"""
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

THU_MUC = Path("du_lieu")
COT = "Ngày hóa đơn"
TU, DEN = date(2026, 1, 1), date(2026, 11, 30)   # kỳ hợp lệ của sổ
GOC_EXCEL = date(1899, 12, 30)                    # ngày số 0 của Excel
SO = re.compile(r"^(\d{1,4})[/.-](\d{1,2})[/.-](\d{2,4})(\s+\d{1,2}:\d{2})?$")
CHU = re.compile(r"^ngày (\d{1,2}) tháng (\d{1,2}) năm (\d{4})$")


def doc_tep(p):
    if p.suffix == ".csv":                       # CSV: giữ nguyên dạng chữ
        return pd.read_csv(p, dtype=str, keep_default_na=False,
                           encoding="utf-8-sig")
    return pd.read_excel(p, dtype=object)        # Excel: giữ đúng kiểu ô


def phan_loai(v):
    """Trả về (loại, giá trị): ngày chắc chắn, cặp số chưa rõ thứ tự, hoặc lỗi."""
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "trống", None
    if isinstance(v, datetime):
        return "ô ngày", v.date()
    if isinstance(v, (int, float)):
        return "số serial", GOC_EXCEL + timedelta(days=int(v))
    s = " ".join(str(v).split())                 # bỏ dấu cách thừa
    if not s:
        return "trống", None
    if m := CHU.fullmatch(s.lower()):            # ngày 5 tháng 3 năm 2026
        d, t, n = map(int, m.groups())
        return "chữ ngày tháng năm", (n, t, d)
    if m := SO.fullmatch(s):
        a, b, c = int(m[1]), int(m[2]), int(m[3])
        if a > 31:                               # năm đứng đầu: 2026-03-05
            return "chữ năm trước", (a, b, c)
        return "chữ hai số", (a, b, c + 2000 if c < 100 else c)
    return "không đọc được", None


def bang_chung(gia_tri):
    """Quyết định thứ tự cho cả tệp dựa trên các ô chữ dạng a/b/năm."""
    cap = [x for loai, x in gia_tri if loai == "chữ hai số"]
    dau = sum(a > 12 for a, b, n in cap)         # số đầu > 12: chắc là ngày
    sau = sum(b > 12 for a, b, n in cap)         # số sau > 12: chắc là ngày
    if dau and not sau:
        return "ngay", f"{dau}/{len(cap)} ô có số đầu lớn hơn 12"
    if sau and not dau:
        return "thang", f"{sau}/{len(cap)} ô có số thứ hai lớn hơn 12"
    if dau and sau:
        return None, f"mâu thuẫn: {dau} ô kiểu ngày trước, {sau} kiểu tháng trước"
    return None, f"{len(cap)} ô chữ, không ô nào có số lớn hơn 12"


def excel_da_dao(gia_tri, thu_tu):
    """Dấu hiệu gõ dd/mm trên máy kiểu Mỹ: Excel nhận ngày <= 12 thành ô ngày
    (đảo ngày-tháng), ngày > 12 nằm lại dạng chữ."""
    chu = [x for loai, x in gia_tri if loai == "chữ hai số"]
    o = [x for loai, x in gia_tri if loai == "ô ngày"]
    return (thu_tu == "ngay" and len(chu) >= 5 and len(o) >= 5
            and all(a > 12 for a, b, n in chu)
            and all(d.day <= 12 for d in o))


def thanh_ngay(loai, x, thu_tu, dao):
    """Đổi một ô thành (ngày, cách đọc) hoặc (None, lý do cần kiểm tra)."""
    if loai in ("trống", "không đọc được"):
        return None, f"ô {loai}"
    if loai == "ô ngày" and dao:
        x = (x.year, x.day, x.month)             # đổi chỗ ngày và tháng
        loai = "ô ngày bị Excel đảo"
    elif loai == "chữ hai số":
        if thu_tu is None:
            return None, "chưa rõ ngày trước hay tháng trước"
        a, b, n = x
        x = (n, b, a) if thu_tu == "ngay" else (n, a, b)
        loai = "chữ ngày/tháng" if thu_tu == "ngay" else "chữ tháng/ngày"
    if isinstance(x, tuple):                     # (năm, tháng, ngày)
        try:
            x = date(*x)
        except ValueError:
            return None, "ngày không tồn tại"
    if not TU <= x <= DEN:
        return None, f"ngoài kỳ {TU:%d/%m/%Y}–{DEN:%d/%m/%Y}"
    return x, loai


def mo_ta_goc(v):
    """Ghi lại ô gốc đúng như Excel lưu, để tra cứu về sau."""
    if isinstance(v, datetime):
        return f"ô ngày {v:%Y-%m-%d}"
    if isinstance(v, (int, float)) and not pd.isna(v):
        return f"số {int(v)}"
    return "" if v is None or pd.isna(v) else str(v)


def sua_tep(p, chi_dinh):
    df = doc_tep(p)
    gia_tri = [phan_loai(v) for v in df[COT]]
    thu_tu, ly_do = bang_chung(gia_tri)
    if p.name in chi_dinh:                       # người dùng đã xác nhận
        thu_tu, ly_do = chi_dinh[p.name], "do bạn chỉ định"
    dao = excel_da_dao(gia_tri, thu_tu)
    kq = [thanh_ngay(loai, x, thu_tu, dao) for loai, x in gia_tri]
    df.insert(0, "Tệp", p.name)
    df["Dòng gốc"] = range(2, len(df) + 2)
    df["Giá trị gốc"] = df[COT].map(mo_ta_goc)
    df[COT] = [d for d, _ in kq]
    df["Cách đọc"] = [c for _, c in kq]
    return df, thu_tu, ly_do, dao


def ghi_excel(tot, loi, ten):
    with pd.ExcelWriter(ten, engine="openpyxl") as w:
        tot.to_excel(w, sheet_name="Hóa đơn", index=False)
        loi.to_excel(w, sheet_name="Cần kiểm tra", index=False)
        ws = w.sheets["Hóa đơn"]
        cot = tot.columns.get_loc(COT) + 1
        for (o,) in ws.iter_rows(min_row=2, min_col=cot, max_col=cot):
            o.number_format = "DD/MM/YYYY"       # ô ngày thật, hiện kiểu VN
        for s in w.sheets.values():
            s.freeze_panes = "A2"
            s.auto_filter.ref = s.dimensions


if __name__ == "__main__":
    chi_dinh = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    tep = sorted(THU_MUC.glob("hoa_don_*.*"))
    phan = []
    for p in tep:
        df, thu_tu, ly_do, dao = sua_tep(p, chi_dinh)
        ten_tt = {"ngay": "ngày trước", "thang": "tháng trước"}
        print(f"{p.name}: {ten_tt.get(thu_tu, 'CHƯA RÕ')} ({ly_do})")
        if dao:
            print("  -> phát hiện Excel đã đảo ngày-tháng ở các ô ngày")
        phan.append(df)
    tat_ca = pd.concat(phan, ignore_index=True)
    co = tat_ca[COT].notna()
    tot = tat_ca[co].sort_values(COT, kind="stable")
    loi = tat_ca[~co].rename(columns={"Cách đọc": "Lý do"})
    cot = ["Tệp", "Dòng gốc", "Số HĐ", "Nhà cung cấp", "Giá trị gốc", COT,
           "Cách đọc", "Số tiền"]
    tot = tot[cot]
    loi = loi[["Tệp", "Dòng gốc", "Số HĐ", "Giá trị gốc", "Lý do"]]
    ghi_excel(tot, loi, "hoa_don_da_sua.xlsx")
    print(f"Đọc {len(tat_ca)} dòng từ {len(tep)} tệp")
    print(f"  Đã thành ngày thật: {len(tot)}")
    for c, n in tot["Cách đọc"].value_counts().items():
        print(f"      {c:<24}{n:>4}")
    print(f"  Cần kiểm tra:       {len(loi)}")
    for c, n in loi["Lý do"].value_counts().items():
        print(f"      {c:<36}{n:>4}")
    print("Đã ghi hoa_don_da_sua.xlsx (sheet Hóa đơn, Cần kiểm tra)")
