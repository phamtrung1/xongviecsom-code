"""Mở lại các file đã tách từ ổ đĩa để đối chiếu với file nguồn, rồi xuất
dữ liệu cho hình ảnh. Mọi con số trên hình đều đọc lại từ file thật."""
import csv
import json
from pathlib import Path

import pandas as pd

from cau_hinh import NGUONG_DON_LON
from tach_ham import so_vn

RA = Path("ket_qua")
nguon = pd.read_excel("don_hang_thang_10.xlsx")
tong_dong = len(nguon)
tong_tien = int(nguon["Doanh thu"].sum())
print(f"Nguồn: {so_vn(tong_dong)} dòng, {so_vn(tong_tien)} đồng")


def doc_bang(mau):
    """Đọc mọi sheet của mọi file khớp mẫu, trả về (số file, bảng gộp)."""
    cac_file = sorted(RA.glob(mau))
    cac_bang = [b for f in cac_file
                for b in pd.read_excel(f, sheet_name=None).values()]
    return len(cac_file), pd.concat(cac_bang, ignore_index=True)


def doi_chieu(ten, so_file, gop):
    """Số dòng, tổng tiền và số mã đơn khác nhau phải bằng file nguồn."""
    dung = (len(gop) == tong_dong
            and int(gop["Doanh thu"].sum()) == tong_tien
            and gop["Mã đơn"].nunique() == tong_dong)
    print(f"{ten:<16}{so_file:>2} file {so_vn(len(gop)):>6} dòng "
          f"{so_vn(gop['Doanh thu'].sum()):>15} đ  "
          f"{'khớp' if dung else 'LỆCH'}")
    return dung


ket_qua = []
so_file_tong = 0
n, theo_cn = doc_bang("theo_chi_nhanh/*.xlsx")
so_file_tong += n
ket_qua.append(doi_chieu("Theo chi nhánh", n, theo_cn))
n, theo_nv = doc_bang("theo_nhan_vien/**/*.xlsx")
so_file_tong += n
ket_qua.append(doi_chieu("Theo nhân viên", n, theo_nv))
n, theo_dk = doc_bang("theo_dieu_kien/*.xlsx")
so_file_tong += n
ket_qua.append(doi_chieu("Theo điều kiện", n, theo_dk))
n, theo_kenh = doc_bang("theo_kenh_ban.xlsx")
so_file_tong += n
ket_qua.append(doi_chieu("Theo kênh bán", n, theo_kenh))
print("Kết luận:", "cả 4 cách tách đều khớp file nguồn" if all(ket_qua)
      else "CÓ CÁCH TÁCH BỊ LỆCH, cần kiểm tra")

# --- Dữ liệu cho hình ảnh ---
theo_cn_tien = (theo_cn.groupby("Chi nhánh")["Doanh thu"]
                .agg(["count", "sum"]).sort_values("sum", ascending=False))
cot = [{"label": cn, "value": round(r["sum"] / 1e6)}
       for cn, r in theo_cn_tien.iterrows()]
Path("cot_chi_nhanh.json").write_text(json.dumps(cot, ensure_ascii=False))

nv = (theo_nv.dropna(subset=["Mã NV"])
      .groupby(["Mã NV", "Nhân viên", "Chi nhánh"])["Doanh thu"]
      .agg(["count", "sum"]).reset_index()
      .sort_values("sum", ascending=False))
with open("bang_nhan_vien.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Mã NV", "Nhân viên", "Chi nhánh", "Số đơn",
                  "Doanh thu (triệu)"])
    for _, r in nv.head(6).iterrows():
        ghi.writerow([r["Mã NV"], r["Nhân viên"], r["Chi nhánh"],
                      r["count"], f"{r['sum'] / 1e6:.1f}".replace(".", ",")])
print("6 nhân viên doanh thu cao nhất (triệu đồng):")
for _, r in nv.head(6).iterrows():
    trieu = f"{r['sum'] / 1e6:.1f}".replace(".", ",")
    print(f"  {r['Mã NV']:<6}{r['Nhân viên']:<17}{r['Chi nhánh']:<17}"
          f"{trieu:>7}")

# Cây thư mục sau khi tách
truoc = ["tach-file/", "├── don_hang_thang_10.xlsx   960 dòng",
         "├── cau_hinh.py", "├── tach_ham.py", "└── tach_file.py"]
sau = ["tach-file/", "├── don_hang_thang_10.xlsx   giữ nguyên",
       "└── ket_qua/"]
nhanh = [("theo_chi_nhanh/", "5 file, mỗi chi nhánh một file"),
         ("theo_nhan_vien/", "20 file + chua_phan_cong.xlsx"),
         ("theo_dieu_kien/", "don_lon.xlsx, don_thuong.xlsx"),
         ("theo_kenh_ban.xlsx", "1 file, 3 sheet")]
for k, (ten, ghi_chu) in enumerate(nhanh):
    sau.append(f"    {'└' if k == len(nhanh) - 1 else '├'}── "
               f"{ten:<19}{ghi_chu}")
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False, indent=1))

# Trang tóm tắt HTML (bảng kết quả) để chụp hình
tien_max = theo_cn_tien["sum"].max()
hang = "".join(
    f"<tr><td>{cn}</td><td class=so>{so_vn(r['count'])}</td>"
    f"<td class=so>{so_vn(r['sum'])}</td>"
    f"<td><div class=thanh style='width:{r['sum'] / tien_max * 150:.0f}px'>"
    f"</div></td></tr>" for cn, r in theo_cn_tien.iterrows())
lon = theo_dk[theo_dk["Doanh thu"] >= NGUONG_DON_LON]
html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>
body {{ margin: 0; background: #F3F6F4; color: #18261F;
        font-family: "Helvetica Neue", Arial, sans-serif; }}
.khung {{ padding: 34px 44px; }}
h1 {{ font-size: 36px; margin: 0 0 6px; }}
.phu {{ font-size: 21px; color: #56665E; margin-bottom: 24px; }}
.so-lieu {{ display: flex; gap: 18px; margin-bottom: 24px; }}
.o {{ flex: 1; background: #fff; border-radius: 14px; padding: 16px 22px;
      border: 1px solid #DCE5E0; }}
.o b {{ display: block; font-size: 34px; color: #1E6B52; }}
.o span {{ font-size: 19px; color: #56665E; }}
.the {{ background: #fff; border-radius: 14px; padding: 16px 22px;
        border: 1px solid #DCE5E0; }}
h2 {{ font-size: 23px; margin: 4px 0 10px; }}
table {{ border-collapse: collapse; font-size: 21px; width: 100%; }}
th, td {{ white-space: nowrap; }}
th {{ text-align: left; color: #56665E; font-weight: 600; padding: 7px 8px;
      border-bottom: 2px solid #DCE5E0; }}
td {{ padding: 8px 8px; border-bottom: 1px solid #EDF1EF; }}
.so {{ text-align: right; font-variant-numeric: tabular-nums; }}
.thanh {{ height: 16px; background: #2FA37A; border-radius: 4px; }}
</style></head><body><div class="khung">
<h1>Bảng kết quả: 1 file nguồn tách thành {so_file_tong} file</h1>
<div class="phu">Dữ liệu mẫu (giả lập) · đọc lại từ các file trong ket_qua/</div>
<div class="so-lieu">
<div class="o"><b>{so_vn(tong_dong)}</b><span>Dòng ở file nguồn</span></div>
<div class="o"><b>{so_vn(tong_tien)} đ</b><span>Tổng doanh thu</span></div>
<div class="o"><b>{so_vn(len(lon))}</b><span>Đơn lớn (từ 20 triệu)</span></div>
<div class="o"><b>{'4/4' if all(ket_qua) else 'LỆCH'}</b>
<span>Cách tách khớp nguồn</span></div>
</div>
<div class="the"><h2>Tách theo chi nhánh</h2><table>
<tr><th>Chi nhánh</th><th>Số đơn</th><th>Doanh thu (đ)</th><th></th></tr>
{hang}</table></div>
</div></body></html>"""
Path("tom_tat.html").write_text(html)
print("Đã xuất: cot_chi_nhanh.json, bang_nhan_vien.csv,")
print("         cay_thu_muc.json, tom_tat.html")
