"""Kiểm tra độ nhạy: nếu viết script lâu gấp 1,5 / 2 / 3 lần ước tính
(chuyện rất hay xảy ra), danh sách Làm ngay còn lại những việc nào?"""
import tieu_chi as tc
from cham_diem import cham_diem, doc_du_lieu, so

MUC = [1, 1.5, 2, 3]
nk, dd = doc_du_lieu(tc.NHAT_KY)
print(f"{'Giờ viết script':<20}{'Làm ngay':>10}{'Xếp hàng':>10}"
      f"{'Chưa đáng':>11}")
for nhan in MUC:
    dem = cham_diem(nk, dd, nhan_gio_viet=nhan)["ket_luan"].value_counts()
    print(f"{'gấp ' + so(nhan) + ' ước tính':<20}{dem.get('Làm ngay', 0):>10}"
          f"{dem.get('Xếp hàng', 0):>10}{dem.get('Chưa đáng', 0):>11}")

b = cham_diem(nk, dd)
print("Hoàn vốn (tháng) theo từng mức:")
print(f"  {'Công việc':<31}" + "".join(f"{'x' + so(n):>7}" for n in MUC))
for _, r in b[b["ket_luan"].isin(tc.THU_TU[:3])].iterrows():
    muc = [r["hoan_von"] * n for n in MUC]
    o = "".join(f"{so(m) + ('*' if m <= tc.LAM_NGAY else ''):>7}" for m in muc)
    print(f"  {r['Công việc']:<31}{o}")
print(f"  (*) hoàn vốn trong {tc.LAM_NGAY} tháng: vẫn ở nhóm Làm ngay")
