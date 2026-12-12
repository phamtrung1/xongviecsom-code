"""Chuẩn hóa danh sách khách hàng: họ tên, số điện thoại, địa chỉ.
Cách chạy: python lam_sach.py [file.xlsx]"""
import sys
from collections import Counter

import pandas as pd
from openpyxl.styles import Font, PatternFill

import quy_tac as qt
from chuan_hoa import chuan_dia_chi, chuan_sdt, chuan_ten, tach_ho_ten

VAO = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/khach_hang_tong_hop.xlsx"
RA = "khach_hang_da_chuan_hoa.xlsx"

bang = pd.read_excel(VAO, dtype=str)            # đọc mọi ô dưới dạng chữ
thieu = [c for c in qt.COT.values() if c not in bang.columns]
if thieu:
    print(f"LỖI: {VAO} thiếu cột:")
    print(f"  {thieu}")
    print(f"  Các cột đang có: {list(bang.columns)}")
    print("  Sửa tên cột trong file, hoặc sửa mục COT trong quy_tac.py.")
    sys.exit(1)
print(f"Đọc {VAO}: {len(bang)} dòng")

dong, nhat_ky = [], []
for i, r in bang.iterrows():
    stt = r.get("STT", i + 1)
    ten, xung_ho, ld_ten, cb_ten = chuan_ten(r[qt.COT["ten"]])
    ho, dem, ten_rieng = tach_ho_ten(ten)
    so, phu, loai, ld_so, cb_so = chuan_sdt(r[qt.COT["sdt"]])
    dc, tinh, ld_dc, cb_dc = chuan_dia_chi(r[qt.COT["dia_chi"]])
    for cot, truoc, sau, ld in [("Họ tên", r[qt.COT["ten"]], ten, ld_ten),
                                ("SĐT", r[qt.COT["sdt"]], so, ld_so),
                                ("Địa chỉ", r[qt.COT["dia_chi"]], dc, ld_dc)]:
        if ld:
            nhat_ky.append([stt, cot, truoc, sau, "; ".join(ld)])
    dong.append({"STT": stt, "Xưng hô": xung_ho, "Họ và tên": ten, "Họ": ho,
                 "Tên đệm": dem, "Tên": ten_rieng, "SĐT": so, "SĐT phụ": phu,
                 "Loại số": loai, "Địa chỉ": dc, "Tỉnh/Thành": tinh,
                 "Cần xem": "; ".join(cb_ten + cb_so + cb_dc)})
kq = pd.DataFrame(dong)

# Cùng một số điện thoại ở nhiều dòng: chỉ đánh dấu, không tự xóa
co_so = kq[kq["SĐT"] != ""]
for so, nhom in co_so.groupby("SĐT"):
    if len(nhom) > 1:
        for j in nhom.index:
            khac = ", ".join(str(x) for x in nhom["STT"] if x != kq.at[j, "STT"])
            ghi = f"Trùng SĐT với dòng {khac}"
            kq.at[j, "Cần xem"] = "; ".join(x for x in [kq.at[j, "Cần xem"],
                                                        ghi] if x)
can_xem = kq[kq["Cần xem"] != ""]
nk = pd.DataFrame(nhat_ky, columns=["STT", "Cột", "Trước", "Sau", "Lý do"])

with pd.ExcelWriter(RA, engine="openpyxl") as ghi:
    kq.to_excel(ghi, sheet_name="Khách hàng", index=False)
    can_xem.to_excel(ghi, sheet_name="Cần xem lại", index=False)
    nk.to_excel(ghi, sheet_name="Nhật ký sửa", index=False)
    for ws in ghi.book.worksheets:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for o in ws[1]:
            o.font = Font(bold=True, color="FFFFFF")
            o.fill = PatternFill("solid", fgColor="1F6F54")
        for cot in ws.columns:
            rong = max(len(str(o.value or "")) for o in cot)
            ws.column_dimensions[cot[0].column_letter].width = min(rong + 2, 48)
        for o in ws["G"] if ws.title != "Nhật ký sửa" else []:
            o.number_format = "@"                # SĐT là chữ, giữ số 0 đầu

# Tóm tắt để soát nhanh
ly_do = Counter(x for s in nk["Lý do"] for x in s.split("; "))
print(f"Đã sửa {len(nk)} ô trên {nk['STT'].nunique()} dòng:")
for cot in ["Họ tên", "SĐT", "Địa chỉ"]:
    print(f"  {cot:<8}{(nk['Cột'] == cot).sum():>4} ô")
print("Lý do sửa nhiều nhất:")
top = ly_do.most_common(10)
for (a, b), (c, d) in zip(top[::2], top[1::2] + [("", "")]):
    print(f"  {a:<22}{b:>4}     {c:<22}{d:>4}")
loai = kq["Loại số"].value_counts()
print("Loại số: " + ", ".join(f"{k} {v}" for k, v in loai.items()))
loai_cb = Counter(x.split(" với")[0].split(":")[0].split(" “")[0]
                  for s in can_xem["Cần xem"] for x in s.split("; "))
print(f"Cần xem lại: {len(can_xem)} dòng")
for k, v in loai_cb.most_common():
    print(f"  {k:<28}{v:>4}")
print(f"Đã ghi {RA}, 3 sheet:")
print("  Khách hàng, Cần xem lại, Nhật ký sửa")
