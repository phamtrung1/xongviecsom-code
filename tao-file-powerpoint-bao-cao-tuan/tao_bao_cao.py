"""Tạo file PowerPoint báo cáo tuần từ file Excel đơn hàng.

Cách dùng:  python tao_bao_cao.py            (tuần mới nhất trong file)
            python tao_bao_cao.py 51         (một tuần chỉ định)
"""
import sys
import textwrap
from pathlib import Path

import pandas as pd

from bieu_do import cot_theo_tuan
from ghi_pptx import Slide, ghi_pptx

FILE_EXCEL = Path("du_lieu/don_hang_Q4_2026.xlsx")
CAN_CO = ["Ngày", "Mã đơn", "Kênh", "Ngành hàng", "Số lượng", "Doanh thu",
          "Trạng thái"]
XANH, DO = "1E6B52", "C0392B"


def vn(so):
    """1234567 -> '1.234.567'"""
    return f"{so:,.0f}".replace(",", ".")


def thap_phan(so, so_le=1):
    """1234.56 -> '1.234,6' (dấu chấm hàng nghìn, dấu phẩy thập phân)."""
    return f"{so:,.{so_le}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def phan_tram(moi, cu):
    """Thay đổi so với kỳ trước: '+5,3%'; không có kỳ trước thì '—'."""
    if not cu:
        return "—"
    return f"{(moi / cu - 1) * 100:+.1f}%".replace(".", ",")


def tinh_tuan(du_lieu, tuan):
    """Gom các con số của một tuần: tổng quan, theo kênh, theo ngành hàng."""
    t = du_lieu[du_lieu["Tuần"] == tuan]
    xong = t[t["Trạng thái"] == "Hoàn thành"]
    return {
        "tuan": tuan, "ngay_dau": t["Ngày"].min(), "ngay_cuoi": t["Ngày"].max(),
        "doanh_thu": int(xong["Doanh thu"].sum()), "so_don": len(xong),
        "ty_le_hoan": (t["Trạng thái"] == "Hoàn trả").mean(),
        "kenh": xong.groupby("Kênh")["Doanh thu"].agg(["count", "sum"]),
        "hoan_kenh": t.groupby("Kênh")["Trạng thái"].agg(
            lambda s: (s == "Hoàn trả").mean()),
        "hang": xong.groupby("Ngành hàng").agg(
            sl=("Số lượng", "sum"), tien=("Doanh thu", "sum")),
    }


# ---- 1) Đọc và kiểm tra file Excel
du_lieu = pd.read_excel(FILE_EXCEL)
thieu = [c for c in CAN_CO if c not in du_lieu.columns]
if thieu:
    sys.exit(f"Lỗi: file thiếu cột {', '.join(thieu)}. Hiện có: "
             f"{', '.join(du_lieu.columns)}")
du_lieu["Ngày"] = pd.to_datetime(du_lieu["Ngày"])
du_lieu["Tuần"] = du_lieu["Ngày"].dt.isocalendar().week.astype(int)
cac_tuan = sorted(du_lieu["Tuần"].unique())
print(f"Đọc {FILE_EXCEL}: {vn(len(du_lieu))} dòng, "
      f"{len(cac_tuan)} tuần ({cac_tuan[0]} đến {cac_tuan[-1]})")

# ---- 2) Chọn tuần báo cáo; không có dữ liệu thì dừng, không tạo file rỗng
tuan = int(sys.argv[1]) if len(sys.argv) > 1 else cac_tuan[-1]
if tuan not in cac_tuan:
    sys.exit(f"Lỗi: không có dữ liệu tuần {tuan}. "
             f"File chỉ có tuần {cac_tuan[0]} đến {cac_tuan[-1]}.")
nay = tinh_tuan(du_lieu, tuan)
truoc = tinh_tuan(du_lieu, tuan - 1) if tuan - 1 in cac_tuan else None
gia_tri_don = nay["doanh_thu"] / nay["so_don"]
print(f"Báo cáo tuần {tuan}: {nay['ngay_dau']:%d/%m/%Y} - "
      f"{nay['ngay_cuoi']:%d/%m/%Y}")
print(f"Doanh thu: {thap_phan(nay['doanh_thu'] / 1e6)} triệu đồng "
      f"({phan_tram(nay['doanh_thu'], truoc and truoc['doanh_thu'])} "
      f"so với tuần {tuan - 1})")
print(f"Số đơn: {vn(nay['so_don'])} | Giá trị TB: {vn(gia_tri_don)} đ | "
      f"Tỷ lệ hoàn: {thap_phan(nay['ty_le_hoan'] * 100)}%")

# ---- 3) Số liệu theo kênh, so với tuần trước
dong_kenh = []
for ten, r in nay["kenh"].sort_values("sum", ascending=False).iterrows():
    cu = truoc["kenh"]["sum"].get(ten) if truoc else None
    dong_kenh.append([ten, vn(r["count"]), thap_phan(r["sum"] / 1e6),
                      thap_phan(cu / 1e6) if cu else "—",
                      phan_tram(r["sum"], cu)])
    print(f"  {ten:<9} {vn(r['count']):>4} đơn {thap_phan(r['sum'] / 1e6):>7}"
          f" triệu  {phan_tram(r['sum'], cu):>7}")

# ---- 4) Dựng các slide
slides = []
s = Slide()                                           # slide 1: tiêu đề
s.chu(0, 0, 33.87, 19.05, "", nen=XANH)
s.chu(2.5, 6, 29, 3.2, f"Báo cáo bán hàng tuần {tuan}", co=44, dam=True,
      mau="FFFFFF", doc="b")
s.chu(2.5, 9.4, 29, 2,
      f"{nay['ngay_dau']:%d/%m/%Y} - {nay['ngay_cuoi']:%d/%m/%Y}  ·  "
      "Cửa hàng đồ gia dụng (dữ liệu giả lập)", co=22, mau="DCEFE7")
slides.append(s)

s = Slide()                                           # slide 2: 4 con số chính
s.chu(1.5, 1, 31, 2, f"Tuần {tuan}: doanh thu {thap_phan(nay['doanh_thu'] / 1e6)}"
      " triệu đồng", co=30, dam=True)
the = [("Doanh thu (triệu đồng)", thap_phan(nay["doanh_thu"] / 1e6),
        phan_tram(nay["doanh_thu"], truoc and truoc["doanh_thu"])),
       ("Số đơn hoàn thành", vn(nay["so_don"]),
        phan_tram(nay["so_don"], truoc and truoc["so_don"])),
       ("Giá trị trung bình/đơn (đ)", vn(gia_tri_don),
        phan_tram(gia_tri_don, truoc and truoc["doanh_thu"] / truoc["so_don"])),
       ("Tỷ lệ đơn hoàn trả", thap_phan(nay["ty_le_hoan"] * 100) + "%",
        f"{(nay['ty_le_hoan'] - truoc['ty_le_hoan']) * 100:+.1f} điểm %"
        .replace(".", ",") if truoc else "—")]
for k, (nhan, so, doi) in enumerate(the):
    x = 1.5 + k * 7.9
    xau = doi.startswith("-") or (k == 3 and doi.startswith("+"))
    s.chu(x, 4.2, 7.4, 8, "", nen="FFFFFF")
    s.chu(x, 4.6, 7.4, 1.6, nhan, co=16, mau="56665E", can="ctr")
    s.chu(x, 6.6, 7.4, 2.4, so, co=34, dam=True, mau=XANH, can="ctr")
    s.chu(x, 9.6, 7.4, 1.4, f"{doi} so với tuần {tuan - 1}" if truoc else doi,
          co=16, dam=True, mau=DO if xau else XANH, can="ctr")
slides.append(s)

tuan_hien = [t for t in cac_tuan if t <= tuan][-12:]  # tối đa 12 tuần gần nhất
tien_tuan = [du_lieu[(du_lieu["Tuần"] == t) & (du_lieu["Trạng thái"] ==
             "Hoàn thành")]["Doanh thu"].sum() / 1e6 for t in tuan_hien]
print("Doanh thu theo tuần (triệu đồng):")
for i in range(0, len(tuan_hien), 6):
    print("  " + "  ".join(f"T{t}: {thap_phan(v, 0)}" for t, v in
                           zip(tuan_hien[i:i + 6], tien_tuan[i:i + 6])))
png = cot_theo_tuan([f"T{t}" for t in tuan_hien], tien_tuan,
                    len(tuan_hien) - 1)
s = Slide()                                           # slide 3: biểu đồ
s.chu(1.5, 1, 31, 2, f"Doanh thu {len(tuan_hien)} tuần gần nhất (triệu đồng)",
      co=30, dam=True)
s.anh(1.5, 3.6, 30.8, 13.3, png, "Biểu đồ cột doanh thu theo tuần")
slides.append(s)

s = Slide()                                           # slide 4: bảng theo kênh
s.chu(1.5, 1, 31, 2, "Doanh thu theo kênh bán", co=30, dam=True)
s.bang(1.5, 4, 30.8, ["Kênh", "Số đơn", f"Tuần {tuan} (triệu)",
                      f"Tuần {tuan - 1} (triệu)", "Thay đổi"],
       dong_kenh, [3, 2, 3, 3, 2], cao_dong=1.8, co=20)
slides.append(s)

tong_hang = nay["hang"]["tien"].sum()                 # slide 5: top ngành hàng
top = nay["hang"].sort_values("tien", ascending=False).head(5)
dong_hang = [[ten, vn(r["sl"]), thap_phan(r["tien"] / 1e6),
              thap_phan(r["tien"] / tong_hang * 100) + "%"]
             for ten, r in top.iterrows()]
print("Top ngành hàng:")
for r in dong_hang[:3]:
    print(f"  {r[0]:<13} {r[2]:>6} triệu  {r[3]:>6}")
s = Slide()
s.chu(1.5, 1, 31, 2, "Top 5 ngành hàng", co=30, dam=True)
s.bang(1.5, 4, 30.8, ["Ngành hàng", "Số lượng", "Doanh thu (triệu)",
                      "Tỷ trọng"], dong_hang, [4, 2, 3, 2],
       cao_dong=1.8, co=20)
slides.append(s)

# slide 6: nhận xét viết theo quy tắc, chỉ từ số liệu thật của tuần
nx = [f"Doanh thu tuần {tuan} đạt {thap_phan(nay['doanh_thu'] / 1e6)} triệu "
      f"đồng ({phan_tram(nay['doanh_thu'], truoc and truoc['doanh_thu'])} "
      f"so với tuần {tuan - 1})."]
if truoc:
    doi = {r[0]: float(r[4].replace(",", ".").rstrip("%")) for r in dong_kenh
           if r[4] != "—"}
    tot, kem = max(doi, key=doi.get), min(doi, key=doi.get)
    nx.append(f"Kênh tăng tốt nhất: {tot} ({thap_phan(doi[tot])}%). "
              f"Kênh kém nhất: {kem} ({thap_phan(doi[kem])}%).")
cao_nhat = nay["hoan_kenh"].idxmax()
nx.append(f"Tỷ lệ hoàn trả cao nhất ở kênh {cao_nhat}: "
          f"{thap_phan(nay['hoan_kenh'].max() * 100)}%.")
nx.append(f"Ngành hàng dẫn đầu: {top.index[0]}, chiếm "
          f"{thap_phan(top['tien'].iloc[0] / tong_hang * 100)}% doanh thu.")
print("Nhận xét tự động (slide 6):")
for dong in nx:
    print(textwrap.fill(dong, 78, initial_indent="  - ",
                        subsequent_indent="    "))
s = Slide()
s.chu(1.5, 1, 31, 2, "Nhận xét nhanh", co=30, dam=True)
for k, dong in enumerate(nx):
    s.chu(1.5, 4 + k * 3.4, 30.8, 3, dong, co=22, nen="FFFFFF", doc="ctr")
slides.append(s)

# ---- 5) Ghi file
ten_file = f"bao_cao_tuan_{tuan}.pptx"
ghi_pptx(ten_file, slides, tieu_de=f"Báo cáo bán hàng tuần {tuan}")
kich_thuoc = Path(ten_file).stat().st_size / 1024
print(f"Đã ghi {ten_file}: {len(slides)} slide, 2 bảng, 1 hình, "
      f"{thap_phan(kich_thuoc)} KB")
