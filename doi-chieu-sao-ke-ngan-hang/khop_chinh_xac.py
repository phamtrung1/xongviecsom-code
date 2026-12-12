"""Cách thứ nhất: ghép hai bên theo đúng ngày và đúng số tiền."""
from doc_du_lieu import doc_sao_ke, doc_so_chi_tiet

nh, so = doc_sao_ke(), doc_so_chi_tiet()
ghep = nh.merge(so, on=["ngay", "so_tien"], how="outer", indicator=True)
khop = (ghep["_merge"] == "both").sum()
chi_nh = (ghep["_merge"] == "left_only").sum()
chi_so = (ghep["_merge"] == "right_only").sum()
print(f"Khớp đúng ngày + đúng tiền : {khop} cặp")
print(f"Chỉ có trên sao kê         : {chi_nh} dòng")
print(f"Chỉ có trên sổ chi tiết    : {chi_so} dòng")
print(f"Tổng số dòng bị báo lệch   : {chi_nh + chi_so}")
