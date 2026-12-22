"""Dựng một trang HTML tự chứa (không link, không script) từ các chỉ số."""
from html import escape

from chi_so import so_vn, trieu, phan_tram

CSS = """
* { box-sizing: border-box; }
body { margin: 0; background: #F3F6F4; color: #18261F;
  font: 16px/1.45 -apple-system, "Segoe UI", Roboto, Arial, sans-serif; }
main { max-width: 760px; margin: 0 auto; padding: 16px; }
h1 { font-size: 22px; margin: 0; }
h2 { font-size: 17px; margin: 22px 0 8px; }
.phu { color: #56665E; font-size: 14px; }
.luoi { display: grid; grid-template-columns: 1fr 1fr; gap: 10px;
  margin-top: 14px; }
.the { background: #fff; border: 1px solid #DCE5E0; border-radius: 12px;
  padding: 12px; }
.the b { display: block; font-size: 22px; color: #1E6B52; }
.the span { font-size: 13px; color: #56665E; }
ul { list-style: none; margin: 0; padding: 0; }
li { background: #fff; border: 1px solid #DCE5E0; border-radius: 12px;
  padding: 10px 12px; margin-bottom: 8px; }
.dong { display: flex; justify-content: space-between; gap: 8px; }
.ten { font-weight: 600; }
svg { display: block; width: 100%; height: 8px; margin: 6px 0 4px; }
.nen { fill: #E4EBE7; }
.dat .gia-tri { fill: #2FA37A; }
.chua .gia-tri { fill: #C2701B; }
.nhom .gia-tri { fill: #5A7F9B; }
.chua .nhan { color: #9A5510; font-weight: 600; }
@media (min-width: 720px) {
  .luoi { grid-template-columns: repeat(4, 1fr); }
}
"""


def thanh(ty_le, mo_ta):
    """Thanh ngang bằng SVG; độ dài tối đa 100% (cắt nếu vượt)."""
    rong = min(ty_le, 1) * 100
    return (f'<svg viewBox="0 0 100 8" preserveAspectRatio="none" '
            f'role="img" aria-label="{escape(mo_ta)}">'
            f'<rect class="nen" width="100" height="8" rx="3"/>'
            f'<rect class="gia-tri" width="{rong:.1f}" height="8" rx="3"/>'
            f'</svg>')


def the_so(gia_tri, nhan):
    return f'<div class="the"><b>{gia_tri}</b><span>{nhan}</span></div>'


def hang_nhan_vien(nv):
    lop = "dat" if nv["dat"] else "chua"
    nhan = "Đạt" if nv["dat"] else "Chưa đạt"
    mo_ta = f"{nv['ten']}: {phan_tram(nv['ty_le'])} mục tiêu"
    return (f'<li class="nv {lop}" data-vnd="{nv["doanh_thu"]}">\n'
            f'<div class="dong"><span class="ten">{escape(nv["ten"])}</span>'
            f'<span>{trieu(nv["doanh_thu"])} tr</span></div>\n'
            f'{thanh(nv["ty_le"], mo_ta)}\n'
            f'<div class="phu">{phan_tram(nv["ty_le"])} của mục tiêu '
            f'{trieu(nv["muc_tieu"])} tr · '
            f'<span class="nhan">{nhan}</span></div>\n</li>')


def hang_nhom(nhom, lon_nhat):
    mo_ta = f"{nhom['ten']}: {trieu(nhom['doanh_thu'])} triệu"
    return (f'<li class="nhom">\n<div class="dong">'
            f'<span>{escape(nhom["ten"])}</span>'
            f'<span>{trieu(nhom["doanh_thu"])} tr</span></div>\n'
            f'{thanh(nhom["doanh_thu"] / lon_nhat, mo_ta)}\n</li>')


def dung_html(cs, ten_file):
    ky = f"{cs['ky'].month}/{cs['ky'].year}"
    den = cs["den_ngay"].strftime("%d/%m/%Y")
    dau = "+" if cs["doi"] >= 0 else "−"
    doi = f"{dau}{phan_tram(abs(cs['doi']))}"
    the = "\n".join([
        the_so(f"{so_vn(cs['tong'])} đ", f"Doanh thu ({doi} so với tháng trước)"),
        the_so(so_vn(cs["so_don"]), f"Số đơn (tháng trước {cs['so_don_truoc']})"),
        the_so(f"{so_vn(cs['cong_no'])} đ", "Còn phải thu"),
        the_so(f"{cs['so_dat']}/{len(cs['nhan_vien'])}", "Nhân viên đạt mục tiêu"),
    ])
    nv = "\n".join(hang_nhan_vien(x) for x in cs["nhan_vien"])
    lon = cs["nhom_hang"][0]["doanh_thu"]
    nhom = "\n".join(hang_nhom(x, lon) for x in cs["nhom_hang"])
    no = "\n".join(
        f'<li><div class="dong"><span>{escape(k["ten"])}</span>'
        f'<span>{so_vn(k["no"])} đ</span></div></li>' for k in cs["khach_no"])
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Báo cáo bán hàng tháng {ky}</title>
<style>{CSS}</style>
</head>
<body>
<main>
<h1>Báo cáo bán hàng tháng {ky}</h1>
<div class="phu">Công ty TNHH Phân phối Bình An (giả định) · số liệu đến {den}</div>
<div class="luoi">
{the}
</div>
<h2>Doanh thu theo nhân viên</h2>
<ul>
{nv}
</ul>
<h2>Theo nhóm hàng</h2>
<ul>
{nhom}
</ul>
<h2>Khách còn nợ nhiều nhất</h2>
<ul>
{no}
</ul>
<p class="phu">Tạo tự động từ {escape(ten_file)}. Dữ liệu mẫu, giả lập.</p>
</main>
</body>
</html>
"""
