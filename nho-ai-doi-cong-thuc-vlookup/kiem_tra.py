"""Chấm điểm một bản dịch: so TỪNG Ô pandas tính ra với giá trị Excel đã
tính sẵn trong file. pandas.read_excel đọc được giá trị mà Excel lưu kèm
công thức, nên ta có sẵn "đáp án" để đối chiếu."""
import json

import pandas as pd

FILE = "du_lieu/don_hang_T11_2026.xlsx"


def so(x):
    return "trống" if pd.isna(x) else f"{x:,.0f}".replace(",", ".")


def khop(a, b):
    if pd.isna(a) or pd.isna(b):
        return pd.isna(a) and pd.isna(b)
    return abs(a - b) < 0.5


def cham_diem(ten, don, nv, don_lon, luu):
    ex = pd.read_excel(FILE, sheet_name=None)
    ex_don = ex["Đơn hàng"].set_index("Mã đơn")
    ex_nv = ex["Tổng hợp"].set_index("Nhân viên")
    ex_lon = ex["Chỉ số"].set_index("Chỉ số").loc["Số đơn từ 5 triệu", "Giá trị"]
    print(f"== {ten}: so với giá trị Excel đã tính ==")
    print(f"Số dòng Đơn hàng: Excel {len(ex_don)}, pandas {len(don)}")
    diem, lech = {}, []
    for c in ["Đơn giá", "Thành tiền"]:                  # từng đơn hàng
        p = don.groupby("Mã đơn")[c].agg(list)
        dung = 0
        for ma, gt in ex_don[c].items():
            v = p.get(ma, [])
            if len(v) == 1 and khop(v[0], gt):
                dung += 1
            else:
                lech.append((ma, c, so(gt), " + ".join(so(x) for x in v)))
        diem[c] = [dung, len(ex_don)]
    p_nv = nv.set_index("Nhân viên")
    for c in ["Số đơn", "Doanh số"]:                     # từng nhân viên
        dung = 0
        for t, gt in ex_nv[c].items():
            if khop(p_nv[c].get(t), gt):
                dung += 1
            else:
                lech.append((t, c, so(gt), so(p_nv[c].get(t))))
        diem[c] = [dung, len(ex_nv)]
    diem["Đơn từ 5 triệu"] = [int(khop(don_lon, ex_lon)), 1]
    if not khop(don_lon, ex_lon):
        lech.append(("Chỉ số", "Đơn từ 5 triệu", so(ex_lon), so(don_lon)))
    for c, (d, n) in diem.items():
        print(f"  {c:<15} khớp {d:>3}/{n} ô")
    d, n = sum(x[0] for x in diem.values()), sum(x[1] for x in diem.values())
    print(f"TỔNG: khớp {d}/{n} ô, lệch {n - d} ô")
    json.dump({"ten": ten, "so_dong": len(don), "diem": diem, "lech": lech,
               "nv": {t: [so(p_nv["Số đơn"].get(t)), so(p_nv["Doanh số"].get(t))]
                      for t in ex_nv.index}},
              open(luu, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return lech
