"""Xếp lịch ca cả tháng: luật cứng trước, công bằng sau. Ghi CSV + Excel."""
import csv
import sys
from datetime import timedelta

from can_bang import doi_cho
from luat import (CAP_CAM, THU, cac_ngay, chenh_lech, doc_du_lieu, gio_nghi,
                  kiem_tra, loai_ngay, nhu_cau, thong_ke)
from quy_dinh import (CA, FILE_NGHI, FILE_NHAN_VIEN, NGHI_GIUA_HAI_CA,
                      THU_TU_XEP, TOI_DA_NGAY_LIEN_TIEP)
from xuat_excel import ghi_excel

file_nghi = sys.argv[1] if len(sys.argv) > 1 else FILE_NGHI
nv, nghi = doc_du_lieu(FILE_NHAN_VIEN, file_nghi)
print(f"{len(nv)} nhân viên, {len(nghi)} ngày xin nghỉ ({file_nghi})")
print(f"Cặp ca bị cấm (nghỉ dưới {NGHI_GIUA_HAI_CA} giờ):")
for a, b in sorted(CAP_CAM):
    print(f"  {CA[a][0]} hôm nay → {CA[b][0]} ngày mai: "
          f"chỉ nghỉ {gio_nghi(a, b):g} giờ")


def ly_do_khong_xep(m, ngay, ca, lich):
    """Trả về lý do không được xếp, hoặc None nếu xếp được."""
    if (m, ngay) in lich:
        return "đã có ca hôm nay"
    if (m, ngay) in nghi:
        return "xin nghỉ: " + nghi[(m, ngay)]
    if ca == "Đ" and nv[m]["Làm ca đêm"] == "Không":
        return "không làm ca đêm"
    hom_qua = lich.get((m, ngay - timedelta(days=1)))
    if (hom_qua, ca) in CAP_CAM:
        return f"hôm qua ca {CA[hom_qua][0]}, nghỉ chưa đủ"
    if chuoi(m, ngay, lich) >= TOI_DA_NGAY_LIEN_TIEP:
        return f"đã làm {chuoi(m, ngay, lich)} ngày liền"
    return None


def chuoi(m, ngay, lich):
    """Số ngày làm liền ngay trước ngày đang xếp."""
    lien = 0
    while (m, ngay - timedelta(days=lien + 1)) in lich:
        lien += 1
    return lien


def diem(m, ngay, ca, tk, stt, lich):
    """Càng nhỏ càng được ưu tiên: ai đang gánh ít hơn thì vào ca."""
    loai = loai_ngay(ngay)
    return (tk[m]["Lễ"] if loai == "lễ" else 0,
            tk[m]["Đ"] if ca == "Đ" else 0,
            tk[m]["Cuối tuần"] if loai == "cuối tuần" else 0,
            tk[m]["Tổng"],
            chuoi(m, ngay, lich),
            tk[m][ca],
            (stt[m] - ngay.day) % len(nv))      # hòa điểm: xoay theo ngày


def xep_ngay(ngay, lich, it_lua_chon_truoc):
    """Xếp đủ người cho mọi ca của một ngày. Trả về (lịch mới, ca bị thiếu)."""
    thu, tk = dict(lich), thong_ke(lich, nv)
    stt = {m: i for i, m in enumerate(nv)}
    for ca in THU_TU_XEP:
        for _ in range(nhu_cau(ngay)[ca]):
            duoc = [m for m in nv if not ly_do_khong_xep(m, ngay, ca, thu)]
            if not duoc:
                return thu, ca

            def khoa(m):
                k = diem(m, ngay, ca, tk, stt, thu)
                if it_lua_chon_truoc:            # ai còn ít ca làm được thì trước
                    k = (sum(not ly_do_khong_xep(m, ngay, c, thu)
                             for c in CA),) + k
                return k
            chon = min(duoc, key=khoa)
            thu[(chon, ngay)] = ca
            tk[chon]["Tổng"] += 1
            tk[chon][ca] += 1
            tk[chon]["Cuối tuần"] += loai_ngay(ngay) == "cuối tuần"
            tk[chon]["Lễ"] += loai_ngay(ngay) == "lễ"
    return thu, None


lich, xep_lai = {}, []
for ngay in cac_ngay():
    thu, thieu = xep_ngay(ngay, lich, it_lua_chon_truoc=False)
    if thieu:                                    # kẹt: xếp lại riêng ngày này
        xep_lai.append(ngay)
        thu, thieu = xep_ngay(ngay, lich, it_lua_chon_truoc=True)
    if thieu:
        print(f"DỪNG: không đủ người cho {THU[ngay.weekday()]} "
              f"{ngay:%d/%m/%Y}, ca {CA[thieu][0]}.")
        for m in nv:
            print(f"  {m} {nv[m]['Họ tên']:<16}"
                  f"{ly_do_khong_xep(m, ngay, thieu, thu) or '?'}")
        print("Cách sửa: duyệt lại đơn nghỉ ngày đó, thêm người hoặc giảm số")
        print("người cần trong quy_dinh.py. Script không tự bớt người của ca.")
        sys.exit(1)
    lich = thu

print(f"Bước 1 xếp {len(lich)} ca trong {len(cac_ngay())} ngày, "
      f"phải xếp lại {len(xep_lai)} ngày vì kẹt")
tk_truoc = thong_ke(lich, nv)
lich, so_lan = doi_cho(lich, nv, nghi)
tk = thong_ke(lich, nv)
loi = kiem_tra(lich, nv, nghi)
print(f"Bước 2 đổi chỗ {so_lan} lần; vi phạm luật: "
      f"{sum(len(x) for x in loi.values())}")
print(f"  {'Ít nhất – nhiều nhất':<16}{'bước 1':>10}{'bước 2':>10}")
for cot, ten in [("Tổng", "tổng ca"), ("Đ", "ca đêm"),
                 ("Cuối tuần", "ca cuối tuần"), ("Lễ", "ca ngày lễ")]:
    a, b = chenh_lech(tk_truoc, nv, cot)
    c, d = chenh_lech(tk, nv, cot)
    print(f"  {ten:<20}{f'{a} – {b}':>10}{f'{c} – {d}':>10}")

with open("lich_ca.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Ngày", "Mã NV", "Ca"])
    for (m, ngay), ca in sorted(lich.items(), key=lambda x: (x[0][1], x[0][0])):
        w.writerow([f"{ngay:%d/%m/%Y}", m, ca])
ten_file = ghi_excel(lich, nv, nghi, tk)
print(f"Đã ghi lich_ca.csv và {ten_file}")
