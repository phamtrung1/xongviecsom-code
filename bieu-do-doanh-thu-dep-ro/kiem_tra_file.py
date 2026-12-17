"""Mở lại file Excel vừa tạo để kiểm tra, không tin vào lời in ra:
file .xlsx thực chất là file zip, mỗi biểu đồ là một file XML bên trong."""
import zipfile
import xml.etree.ElementTree as ET

import pandas as pd

FILE = "bao_cao_doanh_thu.xlsx"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
TEN = {"lineChart": "đường", "barChart/bar": "cột ngang",
       "barChart/col": "cột đứng"}

dat = 0
with zipfile.ZipFile(FILE) as z:
    ds = sorted(f for f in z.namelist() if f.startswith("xl/charts/chart"))
    print(f"{FILE}: tìm thấy {len(ds)} biểu đồ")
    for f in ds:
        goc = ET.fromstring(z.read(f))
        vung = goc.find(f"{C}chart/{C}plotArea")
        loai = []
        for k in vung:
            ten = k.tag.replace(C, "")
            if ten.endswith("Chart"):
                huong = k.find(f"{C}barDir")
                ma = ten + ("/" + huong.get("val") if huong is not None else "")
                loai.append(TEN.get(ma, ma))
        tieu_de = "".join(t.text for t in goc.iter(f"{A}t"))
        min_y = [m.get("val") for m in vung.iter(f"{C}min")]
        so_chuoi = len(list(vung.iter(f"{C}ser")))
        tot = bool(tieu_de) and min_y and all(float(m) == 0 for m in min_y)
        dat += tot
        print(f"  {f[10:]:<11}{' + '.join(loai):<17}{so_chuoi} chuỗi  "
              f"trục từ {','.join(min_y)}  {'OK' if tot else 'XEM LẠI'}")
print(f"Có tiêu đề và trục giá trị từ 0: {dat}/{len(ds)} biểu đồ")

# Kiểm tra chéo: doanh thu 2026 ở cả 4 sheet phải bằng nhau
wb = pd.read_excel(FILE, sheet_name=None)
cot = {"1 Xu hướng": 2026, "2 Nhóm hàng": "Doanh thu",
       "3 Cửa hàng": 2026, "4 Chỉ tiêu": "Thực tế"}
tong = {ten: wb[ten][c].sum() for ten, c in cot.items()}
for ten, v in tong.items():
    print(f"  Tổng 2026 ở sheet {ten:<12}{v:>10,.1f} triệu".replace(",", "_")
          .replace(".", ",").replace("_", "."))
lech = max(tong.values()) - min(tong.values())
ket_luan = "khớp, chỉ lệch do làm tròn" if lech < 1 else "XEM LẠI"
print(f"Lệch lớn nhất giữa các sheet: {lech:.1f} triệu: {ket_luan}"
      .replace(".", ","))
