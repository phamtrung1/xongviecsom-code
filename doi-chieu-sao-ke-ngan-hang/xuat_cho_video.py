"""Xuất dữ liệu thật cho hình ảnh: bảng hai cách ghi, cây thư mục và
bảng đối chiếu số dư dạng HTML (lấy từ ket_qua_doi_chieu.xlsx)."""
import html
import json

import pandas as pd

from doc_du_lieu import vn

nh = pd.read_excel("ket_qua_doi_chieu.xlsx", sheet_name="Sao kê", dtype=str)
so = pd.read_excel("ket_qua_doi_chieu.xlsx", sheet_name="Sổ chi tiết",
                   dtype=str)
for df in (nh, so):
    df["so_tien"] = df.so_tien.astype(int)
    df["so_du"] = df.so_du.astype(int)

# 1) Cùng một giao dịch, hai cách ghi (4 cặp khớp đầu tiên lệch ngày)
cap = so[so.loai == "Khớp"].merge(nh, left_on="cap", right_on="ma",
                                  suffixes=("_so", "_nh"))
cap = cap[cap.ngay_so != cap.ngay_nh].head(4)
pd.DataFrame({
    "Sao kê ghi": cap.ngay_nh.str[:5] + " " + cap.dien_giai_nh,
    "Sổ chi tiết ghi": cap.ngay_so.str[:5] + " " + cap.dien_giai_so,
    "Số tiền": cap.so_tien_so.map(vn),
}).to_csv("hai_cach_ghi.csv", index=False)

# 2) Bảng đối chiếu số dư hai phía
CHO = "Sổ có, ngân hàng chưa có"
du_so, du_nh = so.so_du.iloc[-1], nh.so_du.iloc[-1]
trai = [(f"Số dư cuối kỳ theo sổ chi tiết 112", du_so, True)]
for _, r in nh[~nh.loai.str.startswith("Khớp")].iterrows():
    if r.loai != "Nghi gõ sai số tiền":
        trai.append((f"{r.loai}: {r.dien_giai}", r.so_tien, False))
for _, r in so[so.loai == "Nghi gõ sai số tiền"].iterrows():
    b = nh[nh.ma == r.cap].iloc[0]
    trai.append((f"Gõ sai {r.ma}: sổ {vn(r.so_tien)}, sao kê "
                 f"{vn(b.so_tien)}", b.so_tien - r.so_tien, False))
for _, r in so[so.loai == "Nghi nhập trùng"].iterrows():
    trai.append((f"Hủy bút toán trùng {r.ma}: {r.dien_giai}",
                 -r.so_tien, False))
phai = [("Số dư cuối kỳ theo sao kê", du_nh, True)]
for _, r in so[so.loai == CHO].iterrows():
    phai.append((f"{r.ma} ngày {r.ngay[:5]} ngân hàng chưa trừ",
                 r.so_tien, False))
sau_so = du_so + sum(x for _, x, dau in trai if not dau)
sau_nh = du_nh + sum(x for _, x, dau in phai if not dau)


def bang(dong, sau):
    e = html.escape
    tr = "".join(
        f"<tr class={'dau' if dau else ''}><td>{e(t)}</td>"
        f"<td>{'' if dau or x < 0 else '+'}{vn(x)}</td></tr>"
        for t, x, dau in dong)
    return f"<table>{tr}<tr class=cuoi><td>Sau điều chỉnh</td>" \
           f"<td>{vn(sau)}</td></tr></table>"


ket = "KHỚP" if sau_so == sau_nh else "CHƯA KHỚP"
trang = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>
body{{margin:0;background:#EEF1F5;font-family:Arial,sans-serif;color:#17202A}}
.k{{width:1200px;margin:30px auto;background:#fff;padding:32px 40px;
 border:2px solid #34495E;box-sizing:border-box}}
h1{{font-size:34px;margin:0}} .p{{color:#566573;font-size:21px;margin:6px 0}}
.g{{color:#B03A2E;font-size:19px}}
.c{{display:flex;gap:30px;margin-top:22px}} .c>div{{flex:1}} .c>div:first-child{{flex:1.35}}
h2{{font-size:24px;margin:0 0 8px;color:#1F618D}}
table{{width:100%;border-collapse:collapse;font-size:20px}}
td{{padding:9px 6px;border-bottom:1px solid #D5D8DC}}
td:last-child{{text-align:right;white-space:nowrap;font-family:Menlo,monospace}}
tr.dau td{{font-weight:bold}} tr.cuoi td{{font-weight:bold;background:#EAF2F8}}
.kq{{margin-top:24px;font-size:28px;font-weight:bold;text-align:center;
 padding:14px;background:#E9F7EF;color:#1E8449;border-radius:8px}}
</style></head><body><div class=k>
<h1>Bảng đối chiếu số dư tiền gửi ngân hàng</h1>
<div class=p>Công ty TNHH Thương mại Sao Mai (giả định) · tháng 10/2026</div>
<div class=g>Dữ liệu tổng hợp tạo bằng seed cố định, chỉ để minh họa.</div>
<div class=c><div><h2>Phía sổ chi tiết</h2>{bang(trai, sau_so)}</div>
<div><h2>Phía ngân hàng</h2>{bang(phai, sau_nh)}</div></div>
<div class=kq>{ket}: {vn(sau_so)} đồng = {vn(sau_nh)} đồng</div>
</div></body></html>"""
open("bang_doi_chieu.html", "w", encoding="utf-8").write(trang)

# 3) Cây thư mục trước / sau khi chạy
json.dump({"before": ["sao_ke_ngan_hang.csv", "so_chi_tiet_112.xlsx",
                      "doc_du_lieu.py", "doi_chieu.py", "xuat_cho_video.py"],
           "after": ["ket_qua_doi_chieu.xlsx", "├── sheet Sao kê",
                     "└── sheet Sổ chi tiết", "chenh_lech.csv",
                     "tien_do.json", "bang_doi_chieu.html"]},
          open("cay_thu_muc.json", "w", encoding="utf-8"), ensure_ascii=False)
print(f"Phía sổ: {vn(du_so)} -> sau điều chỉnh {vn(sau_so)}")
print(f"Phía ngân hàng: {vn(du_nh)} -> sau điều chỉnh {vn(sau_nh)}")
print(f"Kết quả: {ket}")
for _, r in so[so.loai == "Nghi gõ sai số tiền"].iterrows():
    d = nh[nh.ma == r.cap].so_tien.iloc[0] - r.so_tien
    goi_y = f" = 9 x {vn(d // 9)}: nghi đảo chữ số" if d % 9 == 0 else ""
    print(f"Gõ sai {r.ma}: chênh {vn(d)}{goi_y}")
