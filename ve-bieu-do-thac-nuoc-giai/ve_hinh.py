"""Vẽ biểu đồ thác nước thành SVG (nhúng trong trang HTML), không cần thư viện."""
from html import escape

from cau_noi import khoang_truc, so_vn

MAU = {"tang": "#0ca30c", "giam": "#d03b3b", "tong": "#4a4a47"}


def xuong_dong(chu, toi_da=15):
    if len(chu) <= toi_da or " " not in chu:
        return [chu]
    tu = chu.split(" ")
    for i in range(len(tu) - 1, 0, -1):
        if len(" ".join(tu[:i])) <= toi_da:
            return [" ".join(tu[:i]), " ".join(tu[i:])]
    return [chu]


def ve_svg(buoc, tieu_de, nhan_tong, rong=1560, cao=660):
    duoi, tren = khoang_truc(buoc)
    le_t, le_p, le_tren, le_duoi = 120, 30, 70, 110
    vung_cao = cao - le_tren - le_duoi
    y = lambda v: le_tren + (tren - v) / (tren - duoi) * vung_cao
    o = (rong - le_t - le_p) / len(buoc)
    r = o * 0.58
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{rong}" '
         f'height="{cao}" font-family="Helvetica Neue, Arial, sans-serif">',
         f'<rect width="{rong}" height="{cao}" fill="#fcfcfb"/>',
         f'<text x="{le_t}" y="38" font-size="30" font-weight="700" '
         f'fill="#1a1a19">{escape(tieu_de)}</text>']
    for k, ten in enumerate(("Tăng", "Giảm", "Tổng tháng")):
        x = rong - 470 + k * 150
        mau = MAU[("tang", "giam", "tong")[k]]
        p.append(f'<rect x="{x}" y="20" width="18" height="18" rx="3" '
                 f'fill="{mau}"/><text x="{x + 26}" y="36" font-size="20" '
                 f'fill="#4a4a47">{ten}</text>')
    buoc_luoi = 100 if tren - duoi > 400 else 50
    for g in range(duoi, tren + 1, buoc_luoi):
        p.append(f'<line x1="{le_t}" x2="{rong - le_p}" y1="{y(g):.0f}" '
                 f'y2="{y(g):.0f}" stroke="#e6e6e3" stroke-width="1"/>'
                 f'<text x="{le_t - 12}" y="{y(g) + 7:.0f}" font-size="19" '
                 f'text-anchor="end" fill="#6b6b67">{so_vn(g)}</text>')
    for i, b in enumerate(buoc):
        x = le_t + i * o + (o - r) / 2
        cao_tren, cao_duoi = max(b["tu"], b["den"]) / 1e6, min(
            b["tu"], b["den"]) / 1e6
        if b["loai"] == "tong":
            cao_duoi = duoi
        top, day = y(cao_tren), y(max(cao_duoi, duoi))
        p.append(f'<rect x="{x:.0f}" y="{top:.0f}" width="{r:.0f}" '
                 f'height="{max(day - top, 2):.0f}" rx="4" '
                 f'fill="{MAU[b["loai"]]}"/>')
        gt = b["gia_tri"] / 1e6
        chu = so_vn(gt, 1) if b["loai"] == "tong" else (
            ("+" if gt >= 0 else "−") + so_vn(abs(gt), 1))
        p.append(f'<text x="{x + r / 2:.0f}" y="{top - 9:.0f}" font-size="22" '
                 f'font-weight="700" text-anchor="middle" fill="#1a1a19">'
                 f'{chu}</text>')
        if i < len(buoc) - 1:
            nx = le_t + (i + 1) * o + (o - r) / 2
            p.append(f'<line x1="{x + r:.0f}" x2="{nx:.0f}" '
                     f'y1="{y(b["den"] / 1e6):.0f}" y2="{y(b["den"] / 1e6):.0f}"'
                     f' stroke="#8a8a86" stroke-dasharray="4 4"/>')
        ten = nhan_tong[b["nhan"]] if b["loai"] == "tong" else b["nhan"]
        for j, dong in enumerate(xuong_dong(ten)):
            p.append(f'<text x="{x + r / 2:.0f}" y="{cao - le_duoi + 34 + j * 26}"'
                     f' font-size="21" text-anchor="middle" fill="#1a1a19">'
                     f'{escape(dong)}</text>')
    p.append(f'<text x="{le_t}" y="{cao - 12}" font-size="19" fill="#6b6b67">'
             f'Đơn vị: triệu đồng. Trục dọc bắt đầu từ {so_vn(duoi)} '
             f'triệu đồng, không phải 0.</text></svg>')
    return "\n".join(p)


def trang_html(svg):
    return ('<!doctype html><html lang="vi"><head><meta charset="utf-8">'
            '<style>body{margin:0;background:#fcfcfb}</style></head><body>'
            + svg + "</body></html>")
