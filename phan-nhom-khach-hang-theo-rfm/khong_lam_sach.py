"""Nếu bỏ qua bước làm sạch thì kết quả phân nhóm lệch bao nhiêu?"""
import pandas as pd

import quy_tac as Q
from rfm import FILE, cham_diem, doc_don_hang, gan_nhom, lam_sach, so
from rfm import tinh_rfm

tho = doc_don_hang(FILE)
# Cách làm vội: lấy nguyên số điện thoại trong file làm mã khách,
# tính cả đơn hủy, hoàn hàng, đang giao và dòng lặp
voi = tho.assign(khach=tho["sdt"])
sai = gan_nhom(cham_diem(tinh_rfm(voi)))
df, _, _ = lam_sach(tho)
dung = gan_nhom(cham_diem(tinh_rfm(df)))

thu_tu = [ten for ten, _, _ in Q.NHOM]
bang = pd.DataFrame({"Không làm sạch": sai["nhom"].value_counts(),
                     "Đã làm sạch": dung["nhom"].value_counts()})
bang = bang.reindex(thu_tu).fillna(0).astype(int)
bang["Chênh"] = bang["Không làm sạch"] - bang["Đã làm sạch"]
bang.loc["Tổng số khách"] = [len(sai), len(dung), len(sai) - len(dung)]
print(f"{'':<15}{'Không làm sạch':>15}{'Đã làm sạch':>13}{'Chênh':>8}")
for ten, r in bang.iterrows():
    dau = "+" if r.iloc[2] > 0 else "-" if r.iloc[2] < 0 else ""
    print(f"{ten:<15}{so(r.iloc[0]):>15}{so(r.iloc[1]):>13}"
          f"{dau + so(abs(r.iloc[2])):>8}")
print(f"Doanh thu tính được: {so(voi['tien'].sum())} đ so với "
      f"{so(df['tien'].sum())} đ")
bang.reset_index(names="Nhóm").to_csv("so_sanh_lam_sach.csv", index=False)
print("Đã xuất so_sanh_lam_sach.csv")
