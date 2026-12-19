"""Xuất dữ liệu thật cho hình ảnh trong video: bảng kết quả, cây thư mục,
biểu đồ thực lĩnh theo phòng ban và bản xem trước HTML của phiếu NV001
(cùng nội dung với file PDF)."""
import base64
import html
import json
from pathlib import Path

import pandas as pd

from phieu_luong import (CONG_TY, GHI_CHU, KY_LUONG, NGAY_CONG_CHUAN,
                         COT_TIEN, dinh_dang, doc_bang_luong, noi_dung,
                         tinh_phieu)

kq = pd.read_csv("ket_qua_tao_phieu.csv", dtype={"Thực lĩnh": int})
bang, _ = doc_bang_luong("bang_luong_T11_2026.xlsx")
bang[COT_TIEN] = bang[COT_TIEN].fillna(0)

# 1) Bảng kết quả: 5 phiếu đầu (có NV004, thưởng để trống) + 2 phiếu bị bỏ
chon = pd.concat([kq.head(5), kq[kq["Mã NV"].isin(["NV009", "NV017"])]])
dong = [[r["Mã NV"], dinh_dang(r["Thực lĩnh"]),
         r["File hoặc lý do"] if r["Trạng thái"] == "Đã tạo"
         else "Bỏ qua: " + r["File hoặc lý do"]] for _, r in chon.iterrows()]
dong[3][2] = "Đã tạo, thưởng để trống tính là 0"
pd.DataFrame(dong, columns=["Mã NV", "Thực lĩnh (đồng)", "Kết quả"]).to_csv(
    "bang_ket_qua.csv", index=False, encoding="utf-8")

# 2) Cây thư mục trước / sau khi chạy (liệt kê file thật)
pdfs = [f.name for f in sorted(Path("phieu_luong_T11").glob("*.pdf"))]
truoc = ["bang_luong_T11_2026.xlsx", "phieu_luong.py", "tao_phieu.py",
         "fonts/", "├── BeVietnamPro-Regular.ttf",
         "├── BeVietnamPro-Bold.ttf", "└── OFL.txt"]
sau = ["ket_qua_tao_phieu.csv", "phieu_luong_T11/"]
sau += [f"├── {n}" for n in pdfs[:4]]
sau += [f"│   … thêm {len(pdfs) - 5} file", f"└── {pdfs[-1]}"]
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False))

# 3) Biểu đồ: thực lĩnh trung bình theo phòng ban, chỉ tính phiếu đã tạo
da_tao = kq[kq["Trạng thái"] == "Đã tạo"].merge(bang[["Mã NV", "Phòng ban"]])
tb = (da_tao.groupby("Phòng ban")["Thực lĩnh"].mean() / 1e6).round(1)
tb = tb.sort_values(ascending=False)
json.dump([{"label": k, "value": float(v)} for k, v in tb.items()],
          open("thuc_linh_phong.json", "w", encoding="utf-8"),
          ensure_ascii=False)
print("Thực lĩnh trung bình (triệu đồng, các phiếu đã tạo):")
for k, v in tb.items():
    print(f"  {k:<12}{str(v).replace('.', ','):>6}")


# 4) Bản xem trước HTML của phiếu NV001, nhúng đúng phông dùng trong PDF
def phong(ten, dam):
    b64 = base64.b64encode(Path(f"fonts/{ten}").read_bytes()).decode()
    return (f"@font-face{{font-family:BVP;font-weight:{dam};"
            f"src:url(data:font/ttf;base64,{b64})}}")


p = tinh_phieu(bang[bang["Mã NV"] == "NV001"].iloc[0])
e = html.escape
thong_tin = [("Mã nhân viên", p["Mã NV"]), ("Họ tên", p["Họ tên"]),
             ("Phòng ban", p["Phòng ban"]),
             ("Ngày công", f"{p['Ngày công']} / {NGAY_CONG_CHUAN}")]
tt_html = "".join(f"<div class=n>{e(n)}:</div><div>{e(v)}</div>"
                  for n, v in thong_tin)
dong_html = "".join(
    f"<div class='d {k}'><span>{e(n)}</span><span>"
    f"{'- ' if k == 'tru' else ''}{dinh_dang(v)} đ</span></div>"
    for n, v, k in noi_dung(p))
css = (phong("BeVietnamPro-Regular.ttf", 400)
       + phong("BeVietnamPro-Bold.ttf", 700) + """
html,body{margin:0;background:#E6EAEF}
body{font-family:BVP,sans-serif;color:#151515}
.phieu{box-sizing:border-box;width:840px;height:1120px;margin:30px auto;
 background:#fff;border:3px solid #222;padding:36px 60px;position:relative}
.cty{text-align:center;font-weight:700;font-size:25px}
h1{text-align:center;font-size:56px;margin:14px 0 2px}
.ky{text-align:center;font-size:28px}
.ghi{text-align:center;font-size:19px;color:#AA2828;margin-top:6px}
.tt{display:grid;grid-template-columns:230px 1fr;row-gap:8px;font-size:27px;
 margin:24px 0 18px}.tt .n{font-weight:700}
.d{display:flex;justify-content:space-between;font-size:27px;padding:7px 0}
.d.tong{font-weight:700;border-top:2px solid #222;margin-top:4px}
.d.linh{font-weight:700;font-size:38px;border-top:2px solid #222;
 margin-top:10px;padding-top:12px}
.cuoi{position:absolute;left:0;right:0;bottom:30px;text-align:center;
 font-size:18px;color:#444}""")
trang = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>{css}</style></head><body><div class="phieu">
<div class="cty">{e(CONG_TY)}</div><h1>PHIẾU LƯƠNG</h1>
<div class="ky">{e(KY_LUONG)}</div><div class="ghi">{e(GHI_CHU)}</div>
<div class="tt">{tt_html}</div>{dong_html}
<div class="cuoi">Phiếu gửi riêng cho người nhận, không chuyển tiếp.<br>Thắc mắc xin liên hệ bộ phận Nhân sự.</div>
</div></body></html>"""
Path("xem_truoc_phieu.html").write_text(trang, encoding="utf-8")
print(f"bang_ket_qua.csv: {len(dong)} dòng, cay_thu_muc.json: {len(pdfs)} PDF")
print(f"xem_truoc_phieu.html: {p['Mã NV']}, thực lĩnh "
      f"{dinh_dang(p['Thực lĩnh'])} đồng")
