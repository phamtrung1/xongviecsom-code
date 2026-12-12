"""Xóa dòng trùng thông minh trong danh bạ khách hàng.

Dòng trùng chắc chắn thì xóa (kèm lý do), dòng nghi trùng thì chỉ báo để người xem.
Cách chạy: python xoa_trung.py [file.xlsx]
"""
import json
import sys
from difflib import SequenceMatcher

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

from chuan_hoa import COT_BAT_BUOC, TEN_LOP, khoa_o, tim_ly_do

DUONG_DAN = sys.argv[1] if len(sys.argv) > 1 else "danh_ba_khach_hang.xlsx"
NGUONG_TEN, NGUONG_SDT, NGUONG_EMAIL = 0.85, 0.80, 0.90

bang = pd.read_excel(DUONG_DAN, dtype=str)
thieu = [c for c in COT_BAT_BUOC if c not in bang.columns]
if thieu:
    print(f"LỖI: file {DUONG_DAN} thiếu cột: {', '.join(thieu)}")
    print(f"Các cột đang có: {', '.join(bang.columns)}")
    print("Không xóa gì, không ghi file. Hãy đổi tên cột hoặc gửi lại file.")
    sys.exit(1)
cot_chu = [c for c in bang.columns if c != "Ngày cập nhật"]
bang[cot_chu] = bang[cot_chu].fillna("")
bang["Ngày cập nhật"] = pd.to_datetime(bang["Ngày cập nhật"], errors="coerce")
bang.insert(0, "Dòng Excel", bang.index + 2)
print(f"Đọc {DUONG_DAN}: {len(bang)} dòng x {len(bang.columns) - 1} cột")

# 1) Khóa so sánh ở lớp nới lỏng nhất, rồi gom các dòng cùng khóa
for cot, khoa in [("Họ tên", "k_ten"), ("SĐT", "k_sdt"), ("Email", "k_mail"),
                  ("Tỉnh/Thành", "k_tinh")]:
    bang[khoa] = bang[cot].map(lambda v, c=cot: khoa_o(c, v, 4))
bang["so_o"] = (bang[COT_BAT_BUOC + ["Mã KH"]] != "").sum(axis=1)
khong_sdt = bang["k_sdt"] == ""
print(f"Dòng thiếu SĐT, không tự động xét: {khong_sdt.sum()}")

giu_lai, bi_xoa, so_nhom_xung_dot = [], [], 0
for _, nhom in bang[~khong_sdt].groupby(["k_ten", "k_sdt"], sort=False):
    if len(nhom) == 1:
        continue
    if nhom.loc[nhom["k_mail"] != "", "k_mail"].nunique() > 1:
        so_nhom_xung_dot += 1  # hai email khác nhau: để người quyết định
        continue
    tot = nhom.sort_values(["so_o", "Ngày cập nhật", "Dòng Excel"],
                           ascending=[False, False, True]).iloc[0]
    giu_lai.append(tot["Dòng Excel"])
    for _, r in nhom.iterrows():
        if r["Dòng Excel"] != tot["Dòng Excel"]:
            bi_xoa.append({"Dòng Excel": r["Dòng Excel"], "Họ tên": r["Họ tên"],
                           "SĐT": r["SĐT"], "Email": r["Email"],
                           "Lý do": tim_ly_do(r, tot),
                           "Giữ lại dòng": tot["Dòng Excel"]})
xoa = pd.DataFrame(bi_xoa, columns=["Dòng Excel", "Họ tên", "SĐT", "Email",
                                    "Lý do", "Giữ lại dòng"])
sach = bang[~bang["Dòng Excel"].isin(xoa["Dòng Excel"])]
print("Dòng trùng đã xóa, chia theo lớp so khớp:")
dem_ly_do = xoa["Lý do"].value_counts()
for ten in TEN_LOP + ["Thiếu ô dữ liệu", "Khác nhau"]:
    if ten in dem_ly_do:
        print(f"  {ten:<22}{dem_ly_do[ten]:>4}")
print(f"Đã xóa {len(xoa)} dòng, còn lại {len(sach)} dòng")
print(f"Nhóm cùng tên, cùng SĐT nhưng email khác, chưa xóa: {so_nhom_xung_dot}")
y_het = bang.drop_duplicates(subset=["Mã KH"] + COT_BAT_BUOC + ["Ngày cập nhật"])
print(f"(drop_duplicates mặc định chỉ xóa được {len(bang) - len(y_het)} dòng)")

# 2) Dòng nghi trùng: so độ giống chữ, chỉ trong cùng tỉnh/thành
cap, da_so = [], 0
for _, nhom in sach.groupby("k_tinh"):
    dong = nhom.to_dict("records")
    for i in range(len(dong)):
        for j in range(i + 1, len(dong)):
            a, b = dong[i], dong[j]
            da_so += 1
            g_ten = SequenceMatcher(None, a["k_ten"], b["k_ten"]).ratio()
            if g_ten < NGUONG_TEN:
                continue
            g_sdt = (SequenceMatcher(None, a["k_sdt"], b["k_sdt"]).ratio()
                     if a["k_sdt"] and b["k_sdt"] else 0)
            g_mail = (SequenceMatcher(None, a["k_mail"], b["k_mail"]).ratio()
                      if a["k_mail"] and b["k_mail"] else 0)
            if g_sdt < NGUONG_SDT and g_mail < NGUONG_EMAIL:
                continue
            if a["k_ten"] == b["k_ten"] and a["k_sdt"] == b["k_sdt"]:
                goi_y = "Cùng tên, cùng SĐT, email khác nhau"
            elif g_sdt >= NGUONG_SDT:
                goi_y = "Tên gần giống, SĐT giống hoặc lệch ít"
            else:
                goi_y = "Tên gần giống, email gần giống"
            cap.append({"Dòng A": a["Dòng Excel"], "Dòng B": b["Dòng Excel"],
                        "Họ tên A": a["Họ tên"], "Họ tên B": b["Họ tên"],
                        "SĐT A": a["SĐT"], "SĐT B": b["SĐT"],
                        "Giống tên": round(g_ten, 2), "Gợi ý": goi_y})
xem_lai = pd.DataFrame(cap)
print(f"Đã so {da_so} cặp dòng; có {len(xem_lai)} cặp nghi trùng cần xem")
for goi_y, so in xem_lai["Gợi ý"].value_counts().items():
    print(f"  {goi_y:<38}{so:>3}")

# 3) Đối chiếu với đáp án lúc tạo dữ liệu (chỉ có với file mẫu)
if DUONG_DAN == "danh_ba_khach_hang.xlsx":
    dap_an = pd.DataFrame(json.load(open("dap_an.json")))
    dap_an = dap_an.set_index("dong")
    tu_dong = {"y_het", "dau_cach", "hoa_thuong", "bo_dau", "kieu_sdt", "thieu_o"}
    dong_xoa = set(xoa["Dòng Excel"])
    can_xoa = 0
    sot = 0
    for _, nhom in dap_an.groupby("nguoi"):
        if nhom["loai"].isin(tu_dong).any():
            can_xoa += len(nhom) - 1
            sot += len(nhom) - 1 - len(dong_xoa & set(nhom.index))
    nham = len(dong_xoa) - (can_xoa - sot)
    thieu_o = dap_an[dap_an["loai"] == "thieu_o"]["nguoi"].unique()
    giu_du = 0
    for n in thieu_o:
        dong_cua_n = dap_an[dap_an["nguoi"] == n].index
        con_lai = sach[sach["Dòng Excel"].isin(dong_cua_n)]
        giu_du += int(con_lai["Email"].iloc[0] != "")
    cap_bao = [(dap_an.loc[a, "nhom"], dap_an.loc[b, "nhom"])
               for a, b in zip(xem_lai["Dòng A"], xem_lai["Dòng B"])]
    cung_nhom = {x for x, y in cap_bao if x == y}
    gan = set(dap_an[dap_an["loai"] == "gan_dung"]["nhom"])
    xung = set(dap_an[dap_an["loai"] == "xung_dot"]["nhom"])
    them_ngoai = sum(1 for x, y in cap_bao if x != y)
    print("Đối chiếu đáp án lúc tạo dữ liệu:")
    print(f"  Cần xóa {can_xoa}, xóa đúng {can_xoa - sot}, "
          f"sót {sot}, xóa nhầm {nham}")
    print(f"  Bản đầy đủ email được giữ: {giu_du}/{len(thieu_o)}")
    print(f"  Cặp tên gõ sai được báo: {len(gan & cung_nhom)}/{len(gan)}")
    print(f"  Cặp cùng tên, chung SĐT được báo: {len(xung & cung_nhom)}/{len(xung)}")
    print(f"  Cặp báo thêm, là hai người khác nhau: {them_ngoai}")

# 4) Ghi file kết quả: file gốc không bị sửa
cot_goc = [c for c in bang.columns[1:7]]
dinh_dang = {"Danh bạ sạch": sach[["Dòng Excel"] + cot_goc],
             "Đã xóa": xoa, "Cần xem lại": xem_lai}
with pd.ExcelWriter("danh_ba_sach.xlsx") as ghi:
    for ten, b in dinh_dang.items():
        b.to_excel(ghi, sheet_name=ten, index=False)
        ws = ghi.sheets[ten]
        for o in ws[1]:
            o.font = Font(bold=True, color="FFFFFF")
            o.fill = PatternFill("solid", fgColor="1E6B52")
            o.alignment = Alignment(vertical="center")
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cot in ws.columns:
            do_rong = max(len(str(o.value or "")) for o in cot) + 3
            ws.column_dimensions[cot[0].column_letter].width = min(do_rong, 38)
        if ten == "Danh bạ sạch":
            for o in ws["G"][1:]:
                o.number_format = "dd/mm/yyyy"
print("Đã ghi danh_ba_sach.xlsx: 3 sheet")
for ten, b in dinh_dang.items():
    print(f"  {ten:<14}{len(b):>4} dòng")
