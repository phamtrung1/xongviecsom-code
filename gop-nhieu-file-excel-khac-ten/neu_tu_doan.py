"""Thí nghiệm: nếu để máy TỰ NHẬN gợi ý có điểm cao nhất thì sao?

Thử trên file Biên Hòa, với ngưỡng điểm 0,8 như nhiều cách làm hay dùng.
"""
import pandas as pd

from khop_cot import doc_tu_dien, goi_y, khoa, so_vn

NGUONG = 0.8
tra = doc_tu_dien()
goc = pd.read_excel("du_lieu/BienHoa_T11.xlsx")

chon = {}                                  # cột chuẩn -> (cột gốc, điểm)
for cot in goc.columns:
    if khoa(cot) in tra:
        continue
    dich, _, diem = goi_y(cot, tra)
    print(f"  {cot!r:<18} -> {dich:<10} điểm {diem:.2f}".replace(".", ","))
    if diem >= NGUONG and diem > chon.get(dich, ("", 0))[1]:
        chon[dich] = (cot, diem)

cot_may_chon = chon["so_tien_no"][0]
print(f"Máy tự chọn cột nợ: {cot_may_chon!r}")
sai = goc[cot_may_chon].sum()
dung = goc["Số tiền còn nợ"].sum()          # đáp án: cột nợ thật của file
print(f"Công nợ Biên Hòa nếu để máy đoán: {so_vn(sai):>13} đồng")
print(f"Công nợ Biên Hòa đúng:            {so_vn(dung):>13} đồng")
print(f"Sai lệch: {so_vn(dung - sai)} đồng, không có thông báo lỗi nào")
