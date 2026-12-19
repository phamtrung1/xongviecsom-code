"""Vẽ dashboard 1 trang (ảnh PNG dọc) từ số liệu tuần, chỉ dùng Pillow.
Cách chạy:  python ve_dashboard.py            (tuần đủ 7 ngày gần nhất)
            python ve_dashboard.py 2026-W50   (chọn tuần)"""
import sys
from datetime import timedelta

from PIL import Image, ImageDraw, ImageFont

import cau_hinh as ch
from so_lieu import THU, doi, pt, so_vn, tong_hop, trieu

NEN, THE, CHU, PHU = "#F2F5F4", "#FFFFFF", "#1B2A27", "#5E6E69"
DAU, NAY, TRUOC = "#1F4E46", "#1F6F63", "#C3CCC9"
TOT, XAU, LUOI = "#1E7B3C", "#B3261E", "#E3E8E6"


def f(co, dam=False):
    return ImageFont.truetype(ch.PHONG_DAM if dam else ch.PHONG, co)


def the(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], 16, fill=THE)


def tam_giac(d, x, y, len_tren, mau):         # mũi tên tăng / giảm
    pts = ([(x, y + 14), (x + 16, y + 14), (x + 8, y)] if len_tren
           else [(x, y), (x + 16, y), (x + 8, y + 14)])
    d.polygon(pts, fill=mau)


def o_kpi(d, x, y, nhan, gia_tri, muc, chu_doi, tot_khi_tang):
    the(d, x, y, 490, 170)
    d.text((x + 28, y + 22), nhan, font=f(26), fill=PHU)
    d.text((x + 28, y + 58), gia_tri, font=f(50, True), fill=CHU)
    tot = (muc >= 0) == tot_khi_tang
    tam_giac(d, x + 28, y + 128, muc >= 0, TOT if tot else XAU)
    d.text((x + 54, y + 120), ("tăng " if muc >= 0 else "giảm ") + chu_doi,
           font=f(24), fill=CHU)


def bieu_do(d, y, nay, truoc):
    the(d, 40, y, 1000, 380)
    d.text((68, y + 22), "Doanh thu theo ngày (triệu đồng)", font=f(30, True),
           fill=CHU)
    for i, (mau, ten) in enumerate([(NAY, "Tuần này"), (TRUOC, "Tuần trước")]):
        lx = 700 + i * 150
        d.rounded_rectangle([lx, y + 32, lx + 18, y + 50], 4, fill=mau)
        d.text((lx + 26, y + 26), ten, font=f(22), fill=PHU)
    day, cao = y + 320, 220                    # đường đáy, chiều cao vùng vẽ
    lon = max(nay["ngay"] + truoc["ngay"])
    buoc = 10_000_000 if lon > 30_000_000 else 5_000_000
    tran = (lon // buoc + 1) * buoc
    for m in range(0, tran + 1, buoc):         # lưới ngang mờ
        yy = day - cao * m / tran
        d.line([110, yy, 1010, yy], fill=LUOI, width=2)
        d.text((100, yy), f"{m // 1_000_000}", font=f(20), fill=PHU,
               anchor="rm")
    for i in range(7):
        cx = 110 + 900 * (i + 0.5) / 7
        for j, (v, mau) in enumerate([(truoc["ngay"][i], TRUOC),
                                      (nay["ngay"][i], NAY)]):
            x0 = cx - 46 + j * 48
            top = day - cao * v / tran
            if v:
                d.rounded_rectangle([x0, top, x0 + 44, day], 4, fill=mau)
                d.rectangle([x0, max(top, day - 4), x0 + 44, day], fill=mau)
        d.text((cx + 24, day - cao * nay["ngay"][i] / tran - 6),
               trieu(nay["ngay"][i]), font=f(20, True), fill=CHU, anchor="mb")
        ngay = nay["t2"] + timedelta(days=i)
        d.text((cx, day + 10), THU[i], font=f(22, True), fill=CHU, anchor="mt")
        d.text((cx, day + 36), f"{ngay:%d/%m}", font=f(18), fill=PHU,
               anchor="mt")
    return y + 380


def bang_nv(d, y, nv):
    h = 112 + 48 * len(nv)
    the(d, 40, y, 1000, h)
    d.text((68, y + 22), "Theo nhân viên", font=f(30, True), fill=CHU)
    d.text((1012, y + 30), f"chỉ tiêu {so_vn(ch.CHI_TIEU_NV)} đ/tuần",
           font=f(20), fill=PHU, anchor="ra")
    cot = [(68, "Nhân viên", "la"), (470, "Đơn", "ra"),
           (690, "Doanh thu (đ)", "ra"), (1012, "Đạt chỉ tiêu", "ra")]
    for x, ten, a in cot:
        d.text((x, y + 76), ten, font=f(20, True), fill=PHU, anchor=a)
    yy = y + 112
    for ten, r in nv.iterrows():
        d.line([68, yy - 6, 1012, yy - 6], fill=LUOI, width=2)
        d.text((68, yy + 6), ten, font=f(24), fill=CHU)
        d.text((470, yy + 6), str(int(r["don"])), font=f(24), fill=CHU, anchor="ra")
        d.text((690, yy + 6), so_vn(r["tien"]), font=f(24), fill=CHU,
               anchor="ra")
        thap = r["dat"] < ch.NGUONG_CANH_BAO
        rong = 150 * min(r["dat"], 1.0)
        d.rounded_rectangle([740, yy + 12, 890, yy + 28], 8, fill=LUOI)
        d.rounded_rectangle([740, yy + 12, 740 + max(rong, 16), yy + 28], 8,
                            fill=XAU if thap else NAY)
        d.text((1012, yy + 6), ("! " if thap else "") + pt(r["dat"], 0),
               font=f(24, thap), fill=CHU, anchor="ra")
        yy += 48
    return y + h


def chu_y(d, y, ds):
    h = 76 + 40 * len(ds)
    d.rounded_rectangle([40, y, 1040, y + h], 16, fill="#FFF3D6")
    d.text((68, y + 20), "Cần chú ý", font=f(28, True), fill=CHU)
    for i, c in enumerate(ds):
        d.text((68, y + 66 + 40 * i), "•  " + c, font=f(24), fill=CHU)
    return y + h


def ve(s):
    nay, truoc = s["nay"], s["truoc"]
    t2, tuan = nay["t2"], nay["t2"].isocalendar().week
    anh = Image.new("RGB", (ch.RONG, 2200), NEN)
    d = ImageDraw.Draw(anh)
    d.rectangle([0, 0, ch.RONG, 170], fill=DAU)
    d.text((40, 30), f"BÁO CÁO TUẦN {tuan}", font=f(54, True), fill="#FFFFFF")
    d.text((40, 108), f"{t2:%d/%m} – {t2 + timedelta(6):%d/%m/%Y} · "
           + ch.TEN_NHOM, font=f(24), fill="#D6E6E1")
    diem = (nay["ty_le_huy"] - truoc["ty_le_huy"]) * 100
    o_kpi(d, 40, 190, "Doanh thu", f"{trieu(nay['tien'])} triệu",
          doi(nay["tien"], truoc["tien"]),
          pt(abs(doi(nay["tien"], truoc["tien"]))), True)
    o_kpi(d, 550, 190, "Đơn hoàn thành", so_vn(nay["don"]),
          doi(nay["don"], truoc["don"]),
          pt(abs(doi(nay["don"], truoc["don"]))), True)
    o_kpi(d, 40, 380, "Giá trị trung bình mỗi đơn", f"{so_vn(nay['tb'])} đ",
          doi(nay["tb"], truoc["tb"]), pt(abs(doi(nay["tb"], truoc["tb"]))),
          True)
    o_kpi(d, 550, 380, "Tỷ lệ đơn hủy", pt(nay["ty_le_huy"]), diem,
          f"{abs(diem):.1f}".replace(".", ",") + " điểm %", False)
    d.text((40, 562), "So với tuần trước "
           f"({t2 - timedelta(7):%d/%m}–{t2 - timedelta(1):%d/%m})",
           font=f(22), fill=PHU)
    y = bieu_do(d, 600, nay, truoc) + 20
    y = bang_nv(d, y, nay["nv"]) + 20
    if s["chu_y"]:
        y = chu_y(d, y, s["chu_y"]) + 20
    for dong in [f"Nguồn: {ch.FILE} · dữ liệu đến {s['cuoi']:%d/%m/%Y} · "
                 "dữ liệu giả lập",
                 f"Đã bỏ {s['trung']} dòng trùng mã đơn · {nay['huy']} đơn hủy "
                 "không tính vào doanh thu"]:
        d.text((40, y), dong, font=f(20), fill=PHU)
        y += 30
    return anh.crop((0, 0, ch.RONG, y + 14))


if __name__ == "__main__":
    s = tong_hop(sys.argv[1] if len(sys.argv) > 1 else None)
    anh = ve(s)
    ten = f"dashboard_tuan_{s['nay']['t2'].isocalendar().week}.png"
    anh.save(ten, optimize=True)
    print(f"Tuần {s['nay']['t2'].isocalendar().week}: doanh thu "
          f"{so_vn(s['nay']['tien'])} đ, {s['nay']['don']} đơn hoàn thành")
    print(f"{len(s['chu_y'])} điểm cần chú ý, {len(s['nay']['nv'])} nhân viên")
    print(f"Đã lưu {ten}: {anh.width} x {anh.height} điểm ảnh")
