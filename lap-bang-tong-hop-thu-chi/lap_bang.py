"""Lập bảng tổng hợp thu chi theo tháng từ sổ quỹ tiền mặt (mỗi tháng một sheet)."""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from ham_so_quy import (COT_BAT_BUOC, TEN_COT, doc_ngay, doc_so, khoa,
                        phan_loai, so_vn, tim_dong_tieu_de)

FILE_SO = "so_quy_2026.xlsx"
FILE_BAO_CAO = "bao_cao_thu_chi.xlsx"

# ---------- Bước 1: đọc từng sheet tháng, tìm dòng tên cột, đổi về tên chuẩn
so_tho = pd.read_excel(FILE_SO, sheet_name=None, header=None)  # mọi sheet, đọc thô
sheet_thang = [t for t in so_tho if re.fullmatch(r"T\d{2}", t)]
bo_qua = [t for t in so_tho if t not in sheet_thang]
print(f"Đọc {FILE_SO}: {len(sheet_thang)} sheet tháng, bỏ qua {', '.join(bo_qua)}")

cac_bang, loi, ton_dau_so, cong_so = [], [], {}, {}
for ten in sheet_thang:
    tho = so_tho[ten]                            # chưa có tên cột
    dong = tim_dong_tieu_de(tho)
    if dong is None:
        loi.append(f"{ten}: không tìm thấy dòng tên cột")
        continue
    bang = tho.iloc[dong + 1:].copy()
    bang.columns = [TEN_COT.get(khoa(o), khoa(o)) for o in tho.iloc[dong]]
    thieu = [cot for cot in COT_BAT_BUOC if cot not in bang.columns]
    if thieu:
        co_san = ", ".join(map(str, tho.iloc[dong].dropna()))
        loi.append(f"{ten}: thiếu cột {', '.join(thieu)}\n"
                   f"    Cột đang có: {co_san}")
        continue
    bang = bang[COT_BAT_BUOC].assign(sheet=ten, dong_excel=bang.index + 1)
    nhan = bang["dien_giai"].map(khoa)
    la_dau_ky = nhan.str.startswith("so du dau ky")
    la_cong = nhan.str.startswith("cong phat sinh")
    ton_dau_so[ten] = doc_so(bang.loc[la_dau_ky, "ton"].iloc[0])
    dong_cong = bang[la_cong].iloc[0]
    cong_so[ten] = (doc_so(dong_cong["thu"]), doc_so(dong_cong["chi"]))
    cac_bang.append(bang[~(la_dau_ky | la_cong) & bang["dien_giai"].notna()])

if loi:  # sheet sai mẫu -> dừng hẳn, không ghi báo cáo thiếu tháng
    print("DỪNG LẠI: có sheet chưa đúng mẫu, chưa ghi báo cáo.")
    for dong_loi in loi:
        print("  *", dong_loi)
    print("Cách sửa: nếu cột chỉ đổi tên, thêm tên mới vào TEN_COT")
    print("(ham_so_quy.py); nếu thiếu thật, nhờ thủ quỹ gửi lại sổ.")
    sys.exit(1)

du = pd.concat(cac_bang, ignore_index=True)
print(f"Được {len(du)} dòng giao dịch; bỏ {len(sheet_thang)} dòng số dư đầu kỳ"
      f" và {len(sheet_thang)} dòng cộng phát sinh")

# ---------- Bước 2: làm sạch, mỗi dòng phải có đúng một trong hai: thu hoặc chi
du["ngay"] = du["ngay"].map(doc_ngay)
for cot in ("thu", "chi", "ton"):
    du[cot] = du[cot].map(doc_so).astype("Int64")
sai = du[du["ngay"].isna() | (du["thu"].notna() == du["chi"].notna())]
if len(sai):
    print("DỪNG LẠI: dòng thiếu ngày, hoặc có cả thu lẫn chi / không có số tiền:")
    for _, r in sai.head(5).iterrows():
        print(f"  * sheet {r['sheet']}, dòng {r['dong_excel']}: {r['dien_giai']}")
    sys.exit(1)
du["huong"] = du["thu"].notna().map({True: "thu", False: "chi"})
du["tien"] = du["thu"].fillna(du["chi"]).astype(int)
du["thang"] = du["sheet"].str[1:].astype(int)
kq = [phan_loai(dg, h) for dg, h in zip(du["dien_giai"], du["huong"])]
du["khoan_muc"] = [k[0] for k in kq]
du["khop_luat"] = [k[1] for k in kq]
so_thu = int((du["huong"] == "thu").sum())
print(f"Có {so_thu} dòng thu, {len(du) - so_thu} dòng chi; "
      f"{int((~du['khop_luat']).sum())} dòng không khớp luật nào (vào mục Khác)")

# ---------- Bước 3: bảng tổng hợp theo tháng, tồn đầu nối từ tồn cuối tháng trước
dong_ton, ton = [], ton_dau_so[sheet_thang[0]]
lech_dong, lech_ton_cuoi, lech_cong = [], [], []
for ten in sheet_thang:
    g = du[du["sheet"] == ten]
    thu = int(g.loc[g["huong"] == "thu", "tien"].sum())
    chi = int(g.loc[g["huong"] == "chi", "tien"].sum())
    chay = ton_dau_so[ten] + g["thu"].fillna(0).cumsum() - g["chi"].fillna(0).cumsum()
    sai_ton = g[g["ton"] != chay]
    if len(sai_ton):
        r = sai_ton.index[0]
        lech_dong.append((ten, g.at[r, "dong_excel"], g.at[r, "ton"], chay[r]))
    if cong_so[ten] != (thu, chi):
        lech_cong.append(ten)
    ton_cuoi = ton + thu - chi
    ton_cuoi_so = int(g["ton"].iloc[-1])
    if ton_cuoi_so != ton_cuoi:
        lech_ton_cuoi.append((ten, ton_cuoi_so, ton_cuoi))
    dong_ton.append({"Tháng": f"Tháng {int(ten[1:])}", "Tồn đầu": ton, "Thu": thu,
                     "Chi": chi, "Tồn cuối": ton_cuoi,
                     "Tồn cuối theo sổ": ton_cuoi_so})
    ton = ton_cuoi
tong_hop = pd.DataFrame(dong_ton)

tong_thu, tong_chi = int(tong_hop["Thu"].sum()), int(tong_hop["Chi"].sum())
nh_thu = int(du.loc[du["khoan_muc"] == "Rút ngân hàng nhập quỹ", "tien"].sum())
nh_chi = int(du.loc[du["khoan_muc"] == "Nộp tiền vào ngân hàng", "tien"].sum())
print(f"Tổng thu 6 tháng: {so_vn(tong_thu)} đ (rút ngân hàng {so_vn(nh_thu)} đ)")
print(f"Tổng chi 6 tháng: {so_vn(tong_chi)} đ (nộp ngân hàng {so_vn(nh_chi)} đ)")
print(f"Không kể chuyển ngân hàng: thu {so_vn(tong_thu - nh_thu)} đ, "
      f"chi {so_vn(tong_chi - nh_chi)} đ")
print(f"Tồn cuối tháng 6 (tính lại): {so_vn(ton)} đ")
dap_an = json.loads(Path("dap_an.json").read_text())
khop = (dap_an["tong_thu"], dap_an["tong_chi"], dap_an["so_dong"],
        dap_an["ton_cuoi_dung"]) == (tong_thu, tong_chi, len(du), ton)
print("Đối chiếu đáp án lúc tạo dữ liệu:", "khớp" if khop else "LỆCH")

print("Kiểm tra sổ:")
print(f"  Cộng phát sinh: {len(sheet_thang) - len(lech_cong)}/{len(sheet_thang)}"
      " tháng khớp với số tính lại")
for ten, dong, ghi, tinh in lech_dong:
    print(f"  Tồn từng dòng: {ten} lệch từ dòng {dong}: sổ ghi {so_vn(ghi)},"
          f" tính lại {so_vn(tinh)}")
for ten, ghi, tinh in lech_ton_cuoi:
    print(f"  Tồn cuối {ten}: sổ ghi {so_vn(ghi)}, tính lại {so_vn(tinh)}"
          f" (+{so_vn(ghi - tinh)})")

# ---------- Bước 4: các bảng tổng hợp theo khoản mục (pivot table)


def theo_muc(huong):
    p = du[du["huong"] == huong].pivot_table(
        index="khoan_muc", columns="thang", values="tien",
        aggfunc="sum", fill_value=0)
    p.columns = [f"Tháng {c}" for c in p.columns]
    p["Cộng"] = p.sum(axis=1)
    p = p.sort_values("Cộng", ascending=False)
    p.loc["Tổng"] = p.sum()
    p.index.name = "Khoản mục"
    return p.reset_index()


chi_tiet = du.rename(columns={"sheet": "Sheet", "dong_excel": "Dòng",
                              "ngay": "Ngày", "so_phieu": "Số phiếu",
                              "dien_giai": "Diễn giải", "huong": "Hướng",
                              "khoan_muc": "Khoản mục", "tien": "Số tiền"})
chi_tiet = chi_tiet[["Sheet", "Dòng", "Ngày", "Số phiếu", "Diễn giải", "Hướng",
                     "Khoản mục", "Số tiền"]]
can_soat = chi_tiet[~du["khop_luat"]].assign(**{"Lý do": "Không khớp luật phân loại"})

# ---------- Bước 5: ghi nhiều sheet và định dạng
BANG = {"Tổng hợp tháng": tong_hop, "Thu theo khoản mục": theo_muc("thu"),
        "Chi theo khoản mục": theo_muc("chi"), "Chi tiết": chi_tiet,
        "Cần soát": can_soat}


def dinh_dang(ws):
    for o in ws[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor="1E6B52")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for i, cot in enumerate(ws.columns, start=1):
        rong = max(len(str(o.value or "")) for o in cot)
        ws.column_dimensions[get_column_letter(i)].width = min(rong + 4, 46)
        for o in cot[1:]:
            if isinstance(o.value, datetime):
                o.number_format = "dd/mm/yyyy"
            elif isinstance(o.value, (int, float)):
                o.number_format = "#,##0"


with pd.ExcelWriter(FILE_BAO_CAO) as ghi:
    for ten_sheet, bang in BANG.items():
        bang.to_excel(ghi, sheet_name=ten_sheet, index=False)
        dinh_dang(ghi.sheets[ten_sheet])
print(f"Đã ghi {FILE_BAO_CAO}: {len(BANG)} sheet, "
      f"trong đó {len(can_soat)} dòng cần soát lại")
