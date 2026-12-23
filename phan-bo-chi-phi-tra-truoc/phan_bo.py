"""Lập bảng phân bổ chi phí trả trước cho một năm từ sổ theo dõi (Excel).
Cách dùng: python phan_bo.py [file_so_theo_doi.xlsx]"""
import numbers
import re
import sys
from datetime import datetime

import pandas as pd

from lich import lich_phan_bo, ten_thang, thang_so, tien
from xuat_excel import ghi_excel

NAM = 2026                                  # năm lập bảng phân bổ
FILE_VAO = "du_lieu/so_theo_doi_cptt.xlsx"
FILE_RA = f"bang_phan_bo_cptt_{NAM}.xlsx"
COT = {"Mã khoản": "ma", "Nội dung": "noi_dung", "Bộ phận": "bo_phan",
       "Ngày chứng từ": "ngay_ct", "Số tiền": "so_tien",
       "Số tháng PB": "so_thang", "Tháng bắt đầu PB": "bat_dau",
       f"Lũy kế PB đến 31/12/{NAM - 1}": "luy_ke"}
TRE_TOI_DA = 1          # bắt đầu PB sau tháng chứng từ hơn 1 tháng: cần xem
DAU_NAM, CUOI_NAM = thang_so(1, NAM), thang_so(12, NAM)
THANG = [f"T{m:02d}" for m in range(1, 13)]


def doc_tien(v):
    """Số nguyên đồng. Nhận ô số, hoặc ô chữ dạng 18.000.000. Sai: None."""
    if isinstance(v, numbers.Number):
        return int(v) if not pd.isna(v) and v == int(v) else None
    if isinstance(v, str) and re.fullmatch(r"\d{1,3}(\.\d{3})*", v.strip()):
        return int(v.strip().replace(".", ""))
    return None


def doc_thang(v):
    """'03/2026', '18/03/2026' hoặc ô ngày -> số thứ tự tháng. Sai: None."""
    if isinstance(v, datetime):
        return thang_so(v.month, v.year)
    m = re.fullmatch(r"(?:\d{1,2}/)?(\d{1,2})/(\d{4})", str(v).strip())
    if m and 1 <= int(m[1]) <= 12:
        return thang_so(int(m[1]), int(m[2]))
    return None


def doc_so(duong_dan):
    """Đọc sổ theo dõi, kiểm tra từng dòng. Có lỗi thì in hết rồi dừng."""
    df = pd.read_excel(duong_dan, dtype=object)
    thieu = [c for c in COT if c not in df.columns]
    if thieu:
        sys.exit(f"Thiếu cột: {', '.join(thieu)}")
    df = df.rename(columns=COT)[list(COT.values())]
    ds, loi = [], []
    for i, r in df.iterrows():
        k = {"ma": r.ma, "noi_dung": r.noi_dung, "bo_phan": r.bo_phan,
             "so_tien": doc_tien(r.so_tien), "so_thang": doc_tien(r.so_thang),
             "bat_dau": doc_thang(r.bat_dau), "ngay_ct": doc_thang(r.ngay_ct),
             "luy_ke": 0 if pd.isna(r.luy_ke) else doc_tien(r.luy_ke)}
        sai = []
        if not k["so_tien"] or k["so_tien"] < 0:
            sai.append(f"Số tiền phải là số đồng lớn hơn 0: {r.so_tien!r}")
        if not k["so_thang"] or not 1 <= k["so_thang"] <= 120:
            sai.append(f"Số tháng PB phải từ 1 đến 120: {r.so_thang!r}")
        if k["bat_dau"] is None:
            sai.append(f"Tháng bắt đầu PB phải dạng mm/yyyy: {r.bat_dau!r}")
        if k["ngay_ct"] is None:
            sai.append(f"Ngày chứng từ không đọc được: {r.ngay_ct!r}")
        if k["luy_ke"] is None or (k["so_tien"] and k["luy_ke"] > k["so_tien"]):
            sai.append(f"Lũy kế sai hoặc lớn hơn số tiền: {r.luy_ke!r}")
        loi += [f"Dòng {i + 2} ({r.ma}): {s}" for s in sai]
        ds.append(k)
    if loi:
        print(f"DỪNG: {len(loi)} lỗi trong {duong_dan}, chưa lập bảng.")
        print("\n".join("  " + x for x in loi))
        print("Sửa các ô trên trong sổ theo dõi rồi chạy lại.")
        sys.exit(1)
    return ds


def lap_bang(ds):
    """Mỗi khoản một dòng: đầu kỳ, phát sinh, 12 tháng, cả năm, cuối kỳ."""
    bang, can_xem = [], []
    for k in ds:
        lich = lich_phan_bo(k["so_tien"], k["so_thang"], k["bat_dau"])
        truoc = sum(v for t, v in lich.items() if t < DAU_NAM)
        trong = [lich.get(t, 0) for t in range(DAU_NAM, CUOI_NAM + 1)]
        moi = k["bat_dau"] >= DAU_NAM            # bắt đầu PB trong năm
        dau_ky = 0 if moi else k["so_tien"] - truoc
        phat_sinh = k["so_tien"] if moi else 0
        bang.append({"Mã khoản": k["ma"], "Nội dung": k["noi_dung"],
                     "Bộ phận": k["bo_phan"], "Số tiền": k["so_tien"],
                     "Số tháng": k["so_thang"],
                     "Từ tháng": ten_thang(min(lich)),
                     "Đến tháng": ten_thang(max(lich)),
                     "Mỗi tháng": lich[min(lich)], "Đầu kỳ": dau_ky,
                     "Phát sinh": phat_sinh, **dict(zip(THANG, trong)),
                     "Cả năm": sum(trong),
                     "Cuối kỳ": dau_ky + phat_sinh - sum(trong)})
        van_de = []
        if k["luy_ke"] != truoc:
            van_de.append(f"Lũy kế sổ cũ lệch {tien(k['luy_ke'] - truoc)} đ "
                          f"(tính lại: {tien(truoc)} đ)")
        if k["bat_dau"] - k["ngay_ct"] > TRE_TOI_DA:
            van_de.append(f"Bắt đầu PB sau chứng từ "
                          f"{k['bat_dau'] - k['ngay_ct']} tháng")
        if max(lich) < DAU_NAM:
            van_de.append(f"Đã PB hết từ {ten_thang(max(lich))}, "
                          "nên tất toán khỏi sổ")
        can_xem += [{"Mã khoản": k["ma"], "Nội dung": k["noi_dung"],
                     "Vấn đề": v, "Kế toán xác nhận": ""} for v in van_de]
        assert sum(lich.values()) == k["so_tien"]      # khớp từng đồng
    return pd.DataFrame(bang), pd.DataFrame(can_xem)


def theo_bo_phan(bang):
    """Tổng hợp theo bộ phận và tháng: số liệu để hạch toán mỗi tháng."""
    bp = bang.groupby("Bộ phận")[THANG + ["Cả năm"]].sum().reset_index()
    tong = bp[THANG + ["Cả năm"]].sum()
    return pd.concat([bp, pd.DataFrame([{"Bộ phận": "Tổng cộng", **tong}])],
                     ignore_index=True)


if __name__ == "__main__":
    file_vao = sys.argv[1] if len(sys.argv) > 1 else FILE_VAO
    ds = doc_so(file_vao)
    bang, can_xem = lap_bang(ds)
    bp = theo_bo_phan(bang)
    print(f"Đọc {file_vao}: {len(ds)} khoản chi phí trả trước")
    print(f"Năm {NAM}: chia đều theo tháng, phần lẻ dồn vào tháng cuối")
    moi = bang["Từ tháng"].str.endswith(str(NAM)).sum()
    het = bang["Đến tháng"].str.endswith(str(NAM)).sum()
    for nhan, so in [(f"Đầu kỳ 01/01/{NAM}", bang["Đầu kỳ"].sum()),
                     (f"Phát sinh ({moi} khoản mới)", bang["Phát sinh"].sum()),
                     (f"Phân bổ trong năm {NAM}", bang["Cả năm"].sum()),
                     (f"Cuối kỳ 31/12/{NAM}", bang["Cuối kỳ"].sum())]:
        print(f"  {nhan:<24}: {tien(int(so)):>15} đ")
    cong = (bang["Đầu kỳ"] + bang["Phát sinh"] - bang["Cả năm"]
            == bang["Cuối kỳ"]).sum()
    print(f"Kiểm tra: đầu kỳ + phát sinh - cả năm = cuối kỳ: "
          f"{cong}/{len(bang)} khoản")
    print("Kiểm tra: lịch từng khoản cộng lại đúng số tiền gốc, lệch 0 đ")
    print(f"Hết phân bổ trong năm: {het} khoản")
    print(f"Số liệu hạch toán tháng 12/{NAM} theo bộ phận:")
    for _, r in bp.iterrows():
        print(f"  {r['Bộ phận']:<10}: {tien(int(r['T12'])):>12} đ")
    print(f"Cần kiểm tra: {len(can_xem)} khoản")
    for _, r in can_xem.iterrows():
        print(f"  {r['Mã khoản']}  {r['Vấn đề']}")
    ghi_excel(FILE_RA, bang, bp, can_xem, NAM)
    print(f"Đã ghi {FILE_RA} (4 sheet)")
