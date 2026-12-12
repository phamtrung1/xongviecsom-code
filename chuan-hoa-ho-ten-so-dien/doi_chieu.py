"""Đối chiếu kết quả với đáp án của dữ liệu giả lập, rồi xuất dữ liệu thật
cho hình minh họa (CSV, JSON, HTML)."""
import html
import json
from collections import Counter

import pandas as pd

import quy_tac as qt

RA = "khach_hang_da_chuan_hoa.xlsx"
wb = {k: v.fillna("") for k, v in
      pd.read_excel(RA, sheet_name=None, dtype=str).items()}
kq, nk = wb["Khách hàng"], wb["Nhật ký sửa"]
da = pd.read_csv("du_lieu/dap_an.csv", dtype=str).fillna("")
tho = pd.read_excel("du_lieu/khach_hang_tong_hop.xlsx", dtype=str).fillna("")
g = kq.merge(da, on="STT", suffixes=("", " đúng"))
co_bao = g["Cần xem"] != ""

print(f"Đối chiếu {RA} với đáp án ({len(g)} dòng):")
print(f"  {'Cột':<12}{'Trước':>7}{'Sau: khớp':>11}{'Chờ xem':>9}"
      f"{'Sai, không báo':>16}")
bang, sai = [], []
for cot, cot_tho in [("Họ và tên", qt.COT["ten"]), ("SĐT", qt.COT["sdt"]),
                     ("Địa chỉ", qt.COT["dia_chi"]), ("Tỉnh/Thành", None)]:
    khop = g[cot] == g[cot + " đúng"]
    truoc = (tho[cot_tho] == da[cot]).sum() if cot_tho else 0
    cho, im = (~khop & co_bao).sum(), (~khop & ~co_bao).sum()
    bang.append([cot, truoc if cot_tho else "-", khop.sum(), cho, im])
    print(f"  {cot:<12}{bang[-1][1]:>7}{khop.sum():>11}{cho:>9}{im:>16}")
    sai += [(r["STT"], cot, r[cot], r[cot + " đúng"])
            for _, r in g[~khop & ~co_bao].iterrows()]
pd.DataFrame(bang, columns=["Cột", "Đúng trước khi chạy", "Khớp đáp án",
                            "Chờ người xem", "Sai, không cảnh báo"]
             ).to_csv("doi_chieu.csv", index=False)
print("Các ô sai mà script KHÔNG cảnh báo:")
for stt, cot, a, b in sai:
    print(f"  dòng {stt}, {cot}: ra {a}, đúng là {b}")
if not sai:
    print("  (không có)")


# Ví dụ trước - sau: mỗi lý do một dòng, lấy từ sheet Nhật ký sửa
def hien(s):                         # cho thấy dấu cách thừa
    return s.replace(" ", "·") if "  " in s or s != s.strip() else s


for cot, ten_file in [("Họ tên", "ten"), ("SĐT", "sdt"), ("Địa chỉ", "dia")]:
    phan = nk[nk["Cột"] == cot]
    da_co, chon, to_hop = set(), [], set()
    for lan in (1, 2):               # lượt 1: lý do mới; lượt 2: tổ hợp mới
        for _, r in phan.iterrows():
            moi = set(r["Lý do"].split("; ")) - da_co
            if (moi if lan == 1 else r["Lý do"] not in to_hop) and \
                    len(chon) < 7:
                da_co |= moi
                to_hop.add(r["Lý do"])
                chon.append([r["STT"], hien(r["Trước"]), r["Sau"],
                             r["Lý do"]])
    pd.DataFrame(chon, columns=["Dòng", "Trước", "Sau", "Lý do"]
                 ).to_csv(f"vi_du_{ten_file}.csv", index=False)
    print(f"vi_du_{ten_file}.csv: {len(chon)} ví dụ, "
          f"{len(da_co)} loại lý do")

ly_do = Counter(x for s in nk["Lý do"] for x in s.split("; "))
json.dump([{"label": k, "value": v} for k, v in ly_do.most_common(8)],
          open("ly_do.json", "w", encoding="utf-8"), ensure_ascii=False)

cx = wb["Cần xem lại"]
nhom = cx["Cần xem"].str.split(";").str[0].str.extract(
    r"^(Thiếu|Số không|Viết tắt|Không rõ|Trùng|Tên có|Họ tên)")[0]
mau = pd.concat([cx[nhom == n].head(2) for n in nhom.dropna().unique()])
mau["Cần xem"] = mau["Cần xem"].str.slice(0, 44)
mau[["STT", "Họ và tên", "SĐT", "Cần xem"]].to_csv("can_xem.csv", index=False)
print(f"can_xem.csv: {len(mau)} dòng mẫu từ {len(cx)} dòng cần xem lại")

# Bảng xem trước sheet Khách hàng (HTML)
COT = ["STT", "Họ và tên", "Họ", "Tên đệm", "Tên", "SĐT", "Loại số",
       "Địa chỉ", "Tỉnh/Thành"]
N = 13
dau = "".join(f"<th>{html.escape(c)}</th>" for c in COT)
than = "".join(
    f"<tr{' class=cam' if r['Cần xem'] else ''}>"
    + "".join(f"<td>{html.escape(str(r[c]))}</td>" for c in COT) + "</tr>"
    for _, r in kq.head(N).iterrows())
trang = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><style>
body{{margin:0;width:1600px;height:760px;overflow:hidden;background:#fff;
font-family:Arial,Helvetica,sans-serif;color:#1d2b26}}
h1{{font-size:30px;margin:18px 28px 4px}} p{{font-size:20px;margin:0 28px 12px;
color:#55655f}} table{{border-collapse:collapse;margin:0 28px;width:1544px}}
th{{background:#1F6F54;color:#fff;font-size:19px;padding:7px 8px;
text-align:left}} td{{font-size:19px;padding:6px 8px;
border-bottom:1px solid #d9e2dd;white-space:nowrap;max-width:430px;
overflow:hidden;text-overflow:ellipsis}}
tr:nth-child(even) td{{background:#f4f8f6}}
tr.cam td{{background:#FBE3D1!important}}
</style><h1>Bảng kết quả: sheet “Khách hàng” ({N}/{len(kq)} dòng đầu)</h1>
<p>Đọc lại từ {RA} do script tạo · dữ liệu giả lập · nền cam: dòng có ghi
chú cần xem</p><table><tr>{dau}</tr>{than}</table>"""
open("khach_hang_xem.html", "w", encoding="utf-8").write(trang)
print("Đã xuất: doi_chieu.csv, ly_do.json, can_xem.csv, khach_hang_xem.html")
