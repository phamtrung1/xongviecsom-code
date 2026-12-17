"""So sánh 3 cách lọc chi phí tăng đột biến trên cùng một sổ chi phí.
Chỉ file này đọc đáp án cài sẵn (du_lieu/dap_an.json) để chấm điểm."""
import json

import pandas as pd

import quy_tac as Q
from phat_hien import cham_diem, doc_so_chi, soi_tung_phieu, tong_theo_thang

df = doc_so_chi("du_lieu/so_chi_phi_2025_2026.xlsx")
bang = tong_theo_thang(df)
kq = cham_diem(bang)                       # 408 ô từ 07/2025 đến 11/2026
dap_an = {(pd.Period(f"{t[3:]}-{t[:2]}", "M"), cn, km)
          for t, cn, km, _ in json.load(open("du_lieu/dap_an.json"))}
tet = {(pd.Period("2026-02", "M"), cn, "Lương nhân viên")
       for cn in df["chi_nhanh"].unique()}

# Cách 1: tăng trên 30% so với tháng liền trước
kq["thang_truoc"] = [bang.loc[(r.chi_nhanh, r.khoan_muc), r.thang - 1]
                     for r in kq.itertuples()]
c1 = kq["thuc_chi"] > kq["thang_truoc"] * 1.3
# Cách 2: trung bình ± 3 độ lệch chuẩn của 6 tháng trước
tb, dl = [], []
for r in kq.itertuples():
    cu = bang.loc[(r.chi_nhanh, r.khoan_muc)][r.thang - 6: r.thang - 1]
    tb.append(cu.mean())
    dl.append(cu.std())
kq["tb"], kq["dl"] = tb, dl
c2 = (kq["thuc_chi"] - kq["tb"]).abs() > 3 * kq["dl"]
# Cách 3: cách trong video (trung vị, điểm lệch, ngưỡng tiền) + soi từng phiếu
pl = soi_tung_phieu(df)
o_phieu = set(zip(pl["thang"], pl["chi_nhanh"], pl["khoan_muc"]))
c3 = kq["bat_thuong"] | pd.Series(
    [(r.thang, r.chi_nhanh, r.khoan_muc) in o_phieu for r in kq.itertuples()],
    index=kq.index)

dong = []
print(f"Cùng {len(kq)} ô số liệu, 7 bất thường cài sẵn + 3 ô thưởng Tết:")
for ten, chon in [("Tăng trên 30% so tháng trước", c1),
                  ("Trung bình ± 3 độ lệch chuẩn", c2),
                  ("Trung vị + ngưỡng tiền + phiếu", c3)]:
    o = set(zip(kq.loc[chon, "thang"], kq.loc[chon, "chi_nhanh"],
                kq.loc[chon, "khoan_muc"]))
    bat, sot = len(o & dap_an), sorted(dap_an - o)
    thua = len(o - dap_an - tet)
    dong.append([ten, len(o), f"{bat}/7", thua])
    print(f"  {ten:<31} báo {len(o):>3} ô · bắt {bat}/7 · báo nhầm {thua}")
    for t, cn, km in sot:
        print(f"      sót: {t.strftime('%m/%Y')} {cn} - {km}")
pd.DataFrame(dong, columns=["Cách lọc", "Số ô phải xem", "Bắt được",
                            "Báo nhầm"]).to_csv("so_sanh_cach.csv",
                                                index=False)

# Vì sao trung bình dễ bị "kéo": vận chuyển Cầu Giấy, tháng sau lần nhập trùng
k = ("Cầu Giấy", "Vận chuyển")
cu = bang.loc[k][pd.Period("2026-05", "M"): pd.Period("2026-10", "M")]
print(f"Ví dụ {k[1]} {k[0]}, 6 tháng 05-10/2026 (có tháng nhập trùng):")
print(f"  trung bình {Q.vnd(cu.mean())} · trung vị {Q.vnd(cu.median())}"
      f" · độ lệch chuẩn {Q.vnd(cu.std())}")
