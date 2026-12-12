"""Cái bẫy của groupby: ô trống bị bỏ qua mà không báo lỗi."""
import pandas as pd

from cau_hinh import CHI_NHANH

df = pd.read_excel("don_hang_thang_10.xlsx")
print(f"Tổng số dòng trong file: {len(df)}")

cn = df.groupby("Chi nhánh")
print(f"groupby thẳng theo Chi nhánh: {cn.ngroups} nhóm "
      f"(chỉ có {len(CHI_NHANH)} chi nhánh)")

nv = df.groupby("Mã NV")
vao = sum(len(p) for _, p in nv)
print(f"groupby theo Mã NV: {nv.ngroups} nhóm, chứa {vao} / {len(df)} dòng")
print(f"  -> {len(df) - vao} dòng biến mất, không có báo lỗi nào")

nv2 = df.groupby("Mã NV", dropna=False)
vao2 = sum(len(p) for _, p in nv2)
print(f"Thêm dropna=False: {nv2.ngroups} nhóm, chứa {vao2} / {len(df)} dòng")
