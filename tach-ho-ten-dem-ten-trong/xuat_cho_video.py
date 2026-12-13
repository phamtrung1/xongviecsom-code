"""Xuất dữ liệu thật cho hình ảnh trong video: bảng kết quả, biểu đồ, cây thư mục,
và bản HTML của bảng kết quả (đọc từ nhan_vien_da_tach.xlsx)."""
import csv
import html
import json
from collections import Counter

from openpyxl import load_workbook

ws = load_workbook("nhan_vien_da_tach.xlsx")["Nhân sự"]
tieu_de, *dong = list(ws.iter_rows(values_only=True))
bang = [{k: v if v is not None else "" for k, v in zip(tieu_de, d)} for d in dong]
goc = {r[0]: r[1] for r in load_workbook("nhan_vien.xlsx")["Nhân sự"].iter_rows(min_row=2, values_only=True)}
for b in bang:
    b["gốc"] = goc[b["Mã NV"]] or ""


def so_chu(b):
    return len(f"{b['Họ']} {b['Tên đệm']} {b['Tên']}".split())


# 1) Bảng kết quả: mỗi loại một dòng tiêu biểu
chon = []
for tim in (lambda b: so_chu(b) == 3 and b["gốc"] == b["gốc"].strip() and b["gốc"].istitle(),
            lambda b: so_chu(b) == 2,
            lambda b: so_chu(b) == 4 and " " not in b["Họ"],
            lambda b: so_chu(b) == 5,
            lambda b: " " in b["Họ"],
            lambda b: b["gốc"].isupper(),
            lambda b: b["gốc"] != b["gốc"].strip(),
            lambda b: b["Ghi chú"] == "Chỉ có một chữ"):
    chon.append(next(b for b in bang if tim(b) and b not in chon))
with open("bang_ket_qua.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Họ và tên (gốc)", "Họ", "Tên đệm", "Tên"])
    for b in chon:
        w.writerow([repr(str(b["gốc"])), b["Họ"], b["Tên đệm"] or "—",
                    b["Tên"] or b["Ghi chú"]])

# 2) Biểu đồ: số dòng theo số chữ trong họ tên (dòng tách được)
dem = Counter(so_chu(b) for b in bang if not b["Ghi chú"])
json.dump([{"label": f"{k} chữ", "value": v} for k, v in sorted(dem.items())],
          open("so_dong_theo_chu.json", "w"), ensure_ascii=False)

# 3) Cây thư mục trước / sau khi chạy
truoc = ["nhan_vien.xlsx", "dap_an.csv", "tach_ten.py", "tach_hang_loat.py",
         "ca_kho.py", "kiem_tra.py"]
json.dump({"before": truoc, "after": truoc[:1] + ["nhan_vien_da_tach.xlsx"] + truoc[1:]},
          open("cay_thu_muc.json", "w"), ensure_ascii=False)

# 4) Bản HTML của bảng kết quả (do script tạo, không phải giao diện Excel)
e = html.escape
cot = ["Mã NV", "gốc", "Họ", "Tên đệm", "Tên", "Ghi chú"]
tren = "".join(f"<th>{e('Họ và tên (gốc)' if c == 'gốc' else c)}</th>" for c in cot)
than = "".join("<tr" + (" class=can" if b["Ghi chú"] else "") + ">" + "".join(
    f"<td>{e(repr(str(b[c])) if c == 'gốc' else str(b[c] or ''))}</td>" for c in cot)
    + "</tr>" for b in bang[:12])
trang = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>
body{{margin:0;padding:34px 44px;background:#EEF1F5;font-family:Arial,sans-serif;color:#17202A}}
h1{{font-size:34px;margin:0 0 6px}} p{{font-size:20px;margin:0 0 18px;color:#46525F}}
table{{border-collapse:collapse;width:100%;font-size:23px;background:#fff}}
th{{background:#1F4E79;color:#fff;text-align:left;padding:10px 14px}}
td{{padding:9px 14px;border-bottom:1px solid #D5DBE2}} tr.can td{{background:#FFF2CC}}
</style></head><body><h1>Bảng kết quả: 12 dòng đầu</h1>
<p>Do script tạo từ nhan_vien_da_tach.xlsx. Dòng vàng là dòng cần xem lại.</p>
<table><tr>{tren}</tr>{than}</table></body></html>"""
open("xem_truoc.html", "w", encoding="utf-8").write(trang)
print(f"bang_ket_qua.csv: {len(chon)} dòng, so_dong_theo_chu.json: {dict(sorted(dem.items()))}")
print(f"xem_truoc.html: 12 dòng đầu trong {len(bang)} dòng")
