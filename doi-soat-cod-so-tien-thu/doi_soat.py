"""Đối soát COD: so bảng kê của Đơn vị vận chuyển A với đơn của cửa hàng."""
import pandas as pd

from bao_cao_excel import ghi_bao_cao
from chuan_hoa import chuan_ma, doc_bang_ke


def tien(so):
    return f"{int(so):,}".replace(",", ".")


don = pd.read_excel("don_hang.xlsx")
don["Mã chuẩn"] = don["Mã đơn"].map(chuan_ma)
ke = doc_bang_ke("doi_soat_dvvc_a.csv")
print(f"Đơn của cửa hàng: {len(don)} | Dòng trong bảng kê: {len(ke)}")

# 1) Tách dòng trùng: cùng mã vận đơn xuất hiện hơn một lần
trung = ke[ke.duplicated("Mã vận đơn", keep="first")]
ke = ke.drop(trung.index)
print(f"Dòng trùng mã vận đơn (tách riêng): {len(trung)}")

# 2) Ghép hai chiều để thấy cả đơn thiếu lẫn mã lạ
ghep = don.merge(ke, on="Mã chuẩn", how="outer", indicator=True,
                 validate="one_to_one")


def phan_loai(d):
    if d["_merge"] == "right_only":
        return "Mã lạ"
    if d["_merge"] == "left_only":
        return "Chưa có trong bảng kê"
    if d["Trạng thái"] == "Hoàn hàng":
        return "Hoàn hàng"
    if d["Tiền thu hộ"] < d["Tiền COD"]:
        return "Thu thiếu"
    if d["Tiền thu hộ"] > d["Tiền COD"]:
        return "Thu thừa"
    return "Khớp"


ghep["Kết quả"] = ghep.apply(phan_loai, axis=1)
ghep["Chênh lệch"] = ghep["Tiền thu hộ"].fillna(0) - ghep["Tiền COD"].fillna(0)

print("Kết quả đối soát:")
for nhom, so in ghep["Kết quả"].value_counts().items():
    print(f"  {nhom:<22} {so:>3}")

# 3) Tiền: bảng kê nói gì, và còn bao nhiêu cần đòi hoặc hỏi lại
tat_ca = pd.concat([ke, trung])
phi = tat_ca["Phí vận chuyển"].sum() + tat_ca["Phí hoàn"].sum()
print(f"Tiền thu hộ theo bảng kê:     {tien(tat_ca['Tiền thu hộ'].sum()):>12}")
print(f"Phí vận chuyển và phí hoàn:   {tien(phi):>12}")
print(f"Bảng kê ghi thực trả:         {tien(tat_ca['Thực trả'].sum()):>12}")

nhom = ghep.groupby("Kết quả")
thu_thieu = -nhom["Chênh lệch"].sum().get("Thu thiếu", 0)
chua_co = nhom["Tiền COD"].sum().get("Chưa có trong bảng kê", 0)
tru_trung = -trung["Thực trả"].sum()
ma_la = nhom["Thực trả"].sum().get("Mã lạ", 0)
can_doi = thu_thieu + chua_co + tru_trung
print("Cần đòi hoặc hỏi lại:")
print(f"  Thu thiếu so với tiền COD:  {tien(thu_thieu):>12}")
print(f"  Chưa có trong bảng kê:      {tien(chua_co):>12}")
print(f"  Phí bị trừ trùng:           {tien(tru_trung):>12}")
print(f"  Cộng:                       {tien(can_doi):>12}")
print(f"Mã lạ, bảng kê vẫn tính:      {tien(ma_la):>12} (hỏi lại)")

tong_hop = [
    ("Thu thiếu so với tiền COD", thu_thieu),
    ("Chưa có trong bảng kê (trước phí)", chua_co),
    ("Phí bị trừ trùng", tru_trung),
    ("Cộng tiền cần đòi hoặc hỏi lại", can_doi),
    ("Mã lạ: bảng kê vẫn tính, cần hỏi lại", ma_la),
    ("Bảng kê ghi thực trả", tat_ca["Thực trả"].sum()),
]
ghi_bao_cao("doi_soat_cod.xlsx", ghep, trung, tong_hop)
print("Đã ghi doi_soat_cod.xlsx: Tổng hợp, Cần xử lý, Chi tiết")
