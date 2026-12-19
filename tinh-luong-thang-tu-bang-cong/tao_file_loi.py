"""Giả lập lỗi hay gặp: dán thêm một dòng vào hồ sơ lương, trùng mã NV012."""
import pandas as pd

hs = pd.read_excel("du_lieu/ho_so_luong.xlsx")
dong = hs[hs["Mã NV"] == "NV012"].copy()
dong["Lương chính"] -= 1_000_000          # dòng cũ trước khi tăng lương, quên xóa
hs = pd.concat([hs, dong], ignore_index=True)
hs.to_excel("du_lieu/ho_so_luong_trung_ma.xlsx", sheet_name="Hồ sơ lương",
            index=False)
print(f"Đã tạo du_lieu/ho_so_luong_trung_ma.xlsx: {len(hs)} dòng")
print("NV012 xuất hiện 2 lần, lương chính khác nhau:")
for _, r in hs[hs["Mã NV"] == "NV012"].iterrows():
    print(f"  {r['Mã NV']}  {r['Họ tên']:<22}{r['Lương chính']:>12,}".replace(",", "."))
ghep = pd.read_excel("du_lieu/bang_cong_T11_2026.xlsx").merge(hs, on="Mã NV")
print(f"Nếu merge thẳng: NV012 thành {(ghep['Mã NV'] == 'NV012').sum()} dòng "
      "trong bảng lương")
