"""Gộp các file công nợ khác tên cột thành một bảng, có bảng ánh xạ để soát."""
import csv
import sys
from pathlib import Path

import pandas as pd

from khop_cot import (BAT_BUOC, TEN_HIEN_THI, chuan_hoa_sdt, doc_tu_dien,
                      goi_y, khoa, so_vn)

tra = doc_tu_dien()
cac_bang, anh_xa, chua_biet, thieu = [], [], [], []
tong_tung_file = 0

for f in sorted(Path("du_lieu").glob("*.xlsx")):
    if f.name.startswith("~$"):              # file tạm khi Excel đang mở
        continue
    goc = pd.read_excel(f, dtype=object)
    nhom = {}                                 # cột chuẩn -> [cột gốc]
    for cot in goc.columns:
        dich = tra.get(khoa(cot))
        if dich is None:
            chua_biet.append((f.name, cot))
            continue
        anh_xa.append([f.name, cot, dich])
        if dich != "bo_qua":
            nhom.setdefault(dich, []).append(cot)
    for c in BAT_BUOC:
        if c not in nhom:
            thieu.append((f.name, TEN_HIEN_THI[c]))
    if chua_biet or thieu:
        continue
    bang = pd.DataFrame(index=goc.index)
    for dich, cac_cot in nhom.items():       # 2 cột cùng nghĩa: lấy ô đầu
        bang[dich] = goc[cac_cot].bfill(axis=1).iloc[:, 0]  # không trống
        if len(cac_cot) > 1:
            ca_hai = int(goc[cac_cot].notna().all(axis=1).sum())
            print(f"  {f.name}: {' + '.join(cac_cot)} -> {dich}")
            print(f"      {ca_hai} dòng có cả hai số, giữ {cac_cot[0]}")
    bang["file_goc"] = f.name
    tong_tung_file += pd.to_numeric(bang["so_tien_no"]).sum()
    cac_bang.append(bang)

if chua_biet or thieu:
    print(f"DỪNG: {len(chua_biet)} tên cột chưa có trong từ điển")
    with open("de_xuat_anh_xa.csv", "w", newline="", encoding="utf-8") as g:
        ghi = csv.writer(g)
        ghi.writerow(["File", "Tên cột gốc", "Gợi ý", "Giống với", "Điểm"])
        for ten_file, cot in chua_biet:
            dich, giong, diem = goi_y(cot, tra)
            diem = f"{diem:.2f}".replace(".", ",")
            ghi.writerow([ten_file, cot, dich, giong, diem])
            print(f"  {ten_file}: {cot!r}")
            print(f"      gợi ý -> {dich} (giống '{giong}', điểm {diem})")
    for ten_file, cot in thieu:
        print(f"  {ten_file}: thiếu cột bắt buộc {cot}")
    print("Hãy duyệt từng gợi ý rồi thêm vào từ điển, sau đó chạy lại.")
    sys.exit(1)

# --- Ghép và chuẩn hóa giá trị
du_lieu = pd.concat(cac_bang, ignore_index=True)
du_lieu["so_tien_no"] = pd.to_numeric(du_lieu["so_tien_no"]).astype("int64")
du_lieu["han_tt"] = pd.to_datetime(du_lieu["han_tt"], dayfirst=True)
ket_qua = [chuan_hoa_sdt(o) for o in du_lieu["sdt"]]
du_lieu["sdt"] = [so for so, _ in ket_qua]
sai_sdt = du_lieu[[not hop_le for _, hop_le in ket_qua]]
du_lieu = du_lieu[list(TEN_HIEN_THI) + ["file_goc"]]

# --- Kiểm tra chéo: không mất dòng, không mất đồng nào
tong = du_lieu["so_tien_no"].sum()
print(f"Gộp {len(cac_bang)} file: {len(du_lieu)} dòng x "
      f"{len(du_lieu.columns)} cột")
print(f"Tổng nợ sau gộp: {so_vn(tong)} đồng, cộng từng file: "
      f"{so_vn(tong_tung_file)} -> "
      f"{'khớp' if tong == tong_tung_file else 'LỆCH'}")
print(f"SĐT: {len(du_lieu) - len(sai_sdt)} hợp lệ, {len(sai_sdt)} cần xem")

# --- Ghi file Excel 3 sheet
bang_anh_xa = pd.DataFrame(anh_xa, columns=["File", "Tên cột gốc",
                                            "Cột chuẩn"])
cac_sheet = {
    "Công nợ": du_lieu.rename(columns=TEN_HIEN_THI | {"file_goc": "File"}),
    "Ánh xạ cột": bang_anh_xa,
    "SĐT cần xem": sai_sdt.rename(columns=TEN_HIEN_THI | {"file_goc": "File"}),
}
with pd.ExcelWriter("cong_no_tong_hop.xlsx",
                    datetime_format="DD/MM/YYYY") as viet:
    for ten, bang in cac_sheet.items():
        bang.to_excel(viet, sheet_name=ten, index=False)
        ws = viet.sheets[ten]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cot in ws.columns:
            rong = max(len(str(o.value or "")) for o in cot)
            ws.column_dimensions[cot[0].column_letter].width = rong + 2
            if cot[0].value == "Số tiền nợ":
                for o in cot[1:]:
                    o.number_format = "#,##0"
print("Đã ghi cong_no_tong_hop.xlsx: " + ", ".join(
    f"{ten} ({len(b)})" for ten, b in cac_sheet.items()))
