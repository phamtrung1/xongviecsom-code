"""Tổng hợp các file xuất đơn hàng của sàn thành báo cáo lãi lỗ (4 sheet)."""
import sys
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from gia_dinh import TY_LE_PHI
from lam_sach import (CAN_CO, TEN_COT, chuan_sku, doc_thoi_gian, doc_tien,
                      doc_trang_thai, khoa, phan_tram, so_vn)
from tinh_lai_lo import tinh_don

THU_MUC = Path("du_lieu")
TIEN = ["sl", "gia_ban", "voucher", "ship_shop", "tong_tt"]
TEN_TT = {"hoan_thanh": "Hoàn thành", "tra_hang": "Trả hàng", "huy": "Đã hủy",
          "dang_giao": "Đang giao"}
loi = []

# 1) Đọc từng file, đổi tên cột về tên chuẩn
cac_bang = []
for thu_tu, f in enumerate(sorted(THU_MUC.glob("don_hang_*.xlsx"))):
    tho = pd.read_excel(f, dtype=object)             # đọc thô, chưa đoán kiểu
    bang = tho.rename(columns={c: TEN_COT[khoa(c)] for c in tho.columns
                               if khoa(c) in TEN_COT})
    thieu = [c for c in CAN_CO if c not in bang.columns]
    if thieu:
        loi.append(f"{f.name}: thiếu cột {', '.join(thieu)}")
        continue
    bang = bang[CAN_CO].copy()                       # bỏ cột người mua, địa chỉ
    bang["file_goc"], bang["thu_tu"] = f.name, thu_tu
    cac_bang.append(bang)
    print(f"  {f.name}: {so_vn(len(bang))} dòng")

# 2) Gộp rồi làm sạch từng cột
df = pd.concat(cac_bang, ignore_index=True)
tong_dong = len(df)
cong_thang = int(df["tong_tt"].map(doc_tien).sum())  # cách cộng sai, để so sánh
print(f"Đã đọc {len(cac_bang)} file, tổng {so_vn(tong_dong)} dòng")
df["thoi_gian"] = df["thoi_gian"].map(doc_thoi_gian)
df["trang_thai"] = df["trang_thai"].map(doc_trang_thai)
df["sku"] = df["sku"].map(chuan_sku)
for c in TIEN:
    df[c] = df[c].map(doc_tien)
o_loi = int(df[CAN_CO].isna().sum().sum())
if o_loi:
    print(f"Có {o_loi} ô không đọc được (ngày, tiền hoặc trạng thái lạ):")
    print(df[CAN_CO].isna().sum()[lambda x: x > 0].to_string())
    sys.exit(1)

# 3) Cùng một dòng sản phẩm có thể nằm trong 2 file: giữ bản của file mới nhất
khoa_dong = ["ma_don", "sku"]
la_ban_cu = df.duplicated(khoa_dong, keep="last")
ban_cu = df[la_ban_cu].set_index(khoa_dong)["trang_thai"]
ban_moi = df[~la_ban_cu].set_index(khoa_dong)["trang_thai"].reindex(ban_cu.index)
da_doi = int((ban_cu != ban_moi).sum())
df = df[~la_ban_cu].sort_values("thoi_gian", kind="stable")
print(f"Bỏ {so_vn(la_ban_cu.sum())} dòng nằm trong 2 file, giữ bản mới nhất")
print(f"  {da_doi} dòng đã đổi trạng thái giữa 2 lần xuất")
don = df.drop_duplicates("ma_don")
dem = don["trang_thai"].value_counts()
print(f"Còn {so_vn(len(df))} dòng sản phẩm của {so_vn(len(don))} đơn hàng:")
print("  " + ", ".join(f"{TEN_TT[k]} {dem.get(k, 0)}" for k in TEN_TT))
print("  (đơn đã hủy và đơn đang giao không tính vào lãi lỗ)")

# 4) Voucher, phí ship, tổng tiền lặp ở mọi dòng của đơn: kiểm tra, không cộng dồn
df["tien_hang"] = df["sl"] * df["gia_ban"]
mot_don = df.groupby("ma_don").agg(hang=("tien_hang", "sum"),
                                   voucher=("voucher", "first"),
                                   tong_tt=("tong_tt", "first"),
                                   trang_thai=("trang_thai", "first"))
khop = int((mot_don["hang"] - mot_don["voucher"] == mot_don["tong_tt"]).sum())
print(f"Tiền hàng trừ voucher khớp cột Tổng thanh toán: {khop}/{len(mot_don)} đơn")
hoan = df["trang_thai"] == "hoan_thanh"
dung = int(mot_don.loc[mot_don["trang_thai"] == "hoan_thanh", "tong_tt"].sum())
cong_lap = int(df.loc[hoan, "tong_tt"].sum())
print(f"Cộng cột Tổng thanh toán trên từng dòng: {so_vn(cong_lap)} đ")
print(f"Cộng mỗi đơn một lần: {so_vn(dung)} đ -> dư {so_vn(cong_lap - dung)} đ")
print(f"Cộng thẳng cột đó của cả 3 file (kể cả đơn hủy): {so_vn(cong_thang)} đ")

# 5) Ghép giá vốn theo SKU; thiếu giá vốn thì dừng, không đoán
gv = pd.read_csv(THU_MUC / "gia_von.csv", dtype={"SKU": str})
gv["SKU"] = gv["SKU"].map(chuan_sku)
gia_von = dict(zip(gv["SKU"], gv["Giá vốn"]))
ten_sp = dict(zip(gv["SKU"], gv["Tên sản phẩm"]))
bao = df[df["trang_thai"].isin(["hoan_thanh", "tra_hang"])]
for sku in sorted(set(bao["sku"]) - set(gia_von)):
    dong_thieu = bao[bao["sku"] == sku]
    loi.append(f"SKU {sku} chưa có giá vốn: {len(dong_thieu)} dòng, trong file "
               + ", ".join(sorted(dong_thieu["file_goc"].unique())))
if loi:
    print("DỪNG, chưa ghi báo cáo vì có lỗi:")
    for x in loi:
        print("  -", x)
    print("Sửa file rồi chạy lại. Không đoán giá vốn.")
    sys.exit(1)

# 6) Tính lãi lỗ từng dòng sản phẩm
ket_qua = []
for _, nhom in bao.groupby("ma_don", sort=False):
    dong = nhom.to_dict("records")
    for d, r in zip(dong, tinh_don(dong, gia_von)):
        ket_qua.append({**d, **r})
ct = pd.DataFrame(ket_qua)
ct["hoan"] = ct["trang_thai"] == "hoan_thanh"
ct["sl_ban"] = ct["sl"].where(ct["hoan"], 0)
cot_tien = ["dt_hang", "voucher", "thuc_thu", "phi_san", "gia_von", "ship", "lai"]
t = {k: int(ct[k].sum()) for k in cot_tien}
ship_tra = int(ct.loc[~ct["hoan"], "ship"].sum())
n_hoan, n_tra = ct[ct["hoan"]]["ma_don"].nunique(), ct[~ct["hoan"]]["ma_don"].nunique()
bien = t["lai"] / t["thuc_thu"]
print(f"Lãi lỗ của {so_vn(n_hoan)} đơn hoàn thành và {n_tra} đơn trả hàng:")
dong_kq = [("Tiền hàng khách đặt", t["dt_hang"]),
           ("- Voucher của shop", t["voucher"]),
           ("= Khách thực trả", t["thuc_thu"]),
           (f"- Phí sàn ước tính {phan_tram(TY_LE_PHI, 0)}", t["phi_san"]),
           ("- Giá vốn hàng bán", t["gia_von"]),
           ("- Ship shop chịu", t["ship"] - ship_tra),
           ("- Mất vì đơn trả hàng", ship_tra),
           ("= Lợi nhuận gộp", t["lai"])]
for ten, so in dong_kq:
    print(f"  {ten:<28}{so_vn(so):>13} đ")
print(f"Biên lợi nhuận: {phan_tram(bien)} trên tiền khách trả")

mot_don_lai = ct.groupby("ma_don", sort=False).agg(
    thoi_gian=("thoi_gian", "first"), trang_thai=("trang_thai", "first"),
    hang=("sku", lambda s: "; ".join(f"{k} x{v}" for k, v in zip(
        s, ct.loc[s.index, "sl"]))),
    thuc_thu=("thuc_thu", "sum"), phi_san=("phi_san", "sum"),
    gia_von=("gia_von", "sum"), ship=("ship", "sum"), lai=("lai", "sum"))
lo = mot_don_lai[(mot_don_lai["trang_thai"] == "hoan_thanh")
                 & (mot_don_lai["lai"] < 0)]
print(f"Đơn hoàn thành bị lỗ: {len(lo)}/{so_vn(n_hoan)} đơn "
      f"({phan_tram(len(lo) / n_hoan)}), lỗ {so_vn(-lo['lai'].sum())} đ")

# 7) Tổng hợp theo sản phẩm, theo tháng
sp = ct.groupby("sku")[["sl_ban", "thuc_thu", "phi_san", "gia_von", "ship",
                        "lai"]].sum()
sp.insert(0, "so_don", ct[ct["hoan"]].groupby("sku")["ma_don"].nunique())
sp = sp.fillna(0).astype(int).sort_values("sl_ban", ascending=False)
sp["bien"] = sp["lai"] / sp["thuc_thu"]
sp.insert(0, "ten", [ten_sp[s] for s in sp.index])
thang = ct.groupby(ct["thoi_gian"].dt.to_period("M"))[
    ["thuc_thu", "phi_san", "gia_von", "ship", "lai"]].sum()
thang.insert(0, "don_tra", ct[~ct["hoan"]].groupby(
    ct["thoi_gian"].dt.to_period("M"))["ma_don"].nunique())
thang.insert(0, "don_hoan", ct[ct["hoan"]].groupby(
    ct["thoi_gian"].dt.to_period("M"))["ma_don"].nunique())
thang = thang.fillna(0).astype(int)
thang["bien"] = thang["lai"] / thang["thuc_thu"]
print("Theo sản phẩm (xếp theo số lượng bán):")
print(f"  {'SKU':<5}{'Sản phẩm':<26}{'SL':>4}{'Lãi (đ)':>11}{'Biên':>8}")
for sku, r in sp.iterrows():
    print(f"  {sku:<5}{r['ten']:<26}{r['sl_ban']:>4}{so_vn(r['lai']):>11}"
          f"{phan_tram(r['bien']):>8}")

# 8) Ghi file Excel 4 sheet, có định dạng
tong_quan = pd.DataFrame(
    [(ten.lstrip("-= "), so) for ten, so in dong_kq]
    + [("Số đơn hoàn thành", n_hoan), ("Số đơn trả hàng", n_tra),
       ("Số đơn hoàn thành bị lỗ", len(lo)), ("Biên lợi nhuận", bien)],
    columns=["Chỉ tiêu", "Giá trị"])
b_sp = sp.reset_index().rename(columns={
    "sku": "SKU", "ten": "Sản phẩm", "so_don": "Số đơn", "sl_ban": "SL bán",
    "thuc_thu": "Khách trả", "phi_san": "Phí sàn", "gia_von": "Giá vốn",
    "ship": "Ship shop chịu", "lai": "Lãi", "bien": "Biên lãi"})
b_thang = thang.reset_index().rename(columns={
    "thoi_gian": "Tháng", "don_hoan": "Đơn hoàn thành", "don_tra": "Đơn trả hàng",
    "thuc_thu": "Khách trả", "phi_san": "Phí sàn", "gia_von": "Giá vốn",
    "ship": "Ship shop chịu", "lai": "Lãi", "bien": "Biên lãi"})
b_thang["Tháng"] = b_thang["Tháng"].dt.strftime("%m/%Y")
b_don = mot_don_lai.reset_index().rename(columns={
    "ma_don": "Mã đơn", "thoi_gian": "Thời gian", "trang_thai": "Trạng thái",
    "hang": "Sản phẩm", "thuc_thu": "Khách trả", "phi_san": "Phí sàn",
    "gia_von": "Giá vốn", "ship": "Ship shop chịu", "lai": "Lãi"})
b_don["Trạng thái"] = b_don["Trạng thái"].map(TEN_TT)
b_don["Thời gian"] = b_don["Thời gian"].dt.strftime("%d/%m/%Y %H:%M")


def dinh_dang(ws):
    """Tiêu đề đậm có nền, cố định dòng đầu, nút lọc, số có dấu phân cách."""
    for o in ws[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor="1E6B52")
        o.alignment = Alignment(horizontal="center")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for cot in ws.columns:
        ten = str(cot[0].value)
        for o in cot[1:]:
            nhan = f"{ten} {ws.cell(o.row, 1).value}"   # tên cột + nhãn dòng
            if isinstance(o.value, (int, float)):
                o.number_format = "0.0%" if "Biên" in nhan else "#,##0"
        rong = max(len(str(o.value)) for o in cot if o.value is not None)
        ws.column_dimensions[get_column_letter(cot[0].column)].width = min(rong + 3, 42)


with pd.ExcelWriter("bao_cao_lai_lo.xlsx", engine="openpyxl") as ghi:
    for ten, b in [("Tổng quan", tong_quan), ("Theo sản phẩm", b_sp),
                   ("Theo tháng", b_thang), ("Chi tiết đơn", b_don)]:
        b.to_excel(ghi, sheet_name=ten, index=False)
        dinh_dang(ghi.sheets[ten])
print("Đã ghi bao_cao_lai_lo.xlsx: Tổng quan, Theo sản phẩm, Theo tháng,")
print(f"  Chi tiết đơn ({so_vn(len(b_don))} dòng)")
