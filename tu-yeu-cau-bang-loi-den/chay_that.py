"""Chạy bản đã nghiệm thu (ban_3) trên file thật, xuất Excel 4 sheet.
Cách chạy: python chay_that.py [file_tam_ung.csv]"""
import sys
from difflib import get_close_matches

import pandas as pd
from openpyxl.styles import Font, PatternFill

from ban_3 import COT_CAN, xu_ly
from phieu_yeu_cau import CAU_HOI, NGAY_BAO_CAO, QUY_TAC, YEU_CAU_BANG_LOI

FILE_TU = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/tam_ung.csv"
tu = pd.read_csv(FILE_TU, dtype=str, keep_default_na=False)
hu = pd.read_csv("du_lieu/hoan_ung.csv", dtype=str, keep_default_na=False)
try:
    ra = xu_ly(tu, hu, pd.to_datetime(NGAY_BAO_CAO, format="%d/%m/%Y"))
except ValueError as loi:
    print(f"DỪNG: {loi}")
    for c in [c for c in COT_CAN if c not in tu.columns]:
        gan = get_close_matches(c, list(tu.columns), n=1, cutoff=0.6)
        print(f"  Thiếu '{c}', cột gần giống trong file: "
              f"{gan[0] if gan else 'không có'}")
    print("  Sửa tên cột trong file, hoặc khai lại COT_CAN, rồi chạy lại.")
    sys.exit(1)

qua = ra[ra["Trạng thái"] == "Quá hạn"].astype({"Số ngày quá hạn": int})
qua = qua.sort_values(
    ["Phòng", "Số ngày quá hạn"], ascending=[True, False])
theo_phong = (qua.groupby("Phòng")
              .agg(**{"Số khoản quá hạn": ("Mã TU", "count"),
                      "Tiền còn phải hoàn": ("Còn phải hoàn", "sum"),
                      "Quá hạn lâu nhất (ngày)": ("Số ngày quá hạn", "max")})
              .sort_values("Tiền còn phải hoàn", ascending=False)
              .reset_index())
cot_ct = ["Phòng", "Mã TU", "Họ tên", "Nội dung", "Số tiền", "Đã hoàn",
          "Còn phải hoàn", "Hạn", "Số ngày quá hạn"]
chi_tiet = qua[cot_ct].assign(Hạn=qua["Hạn"].dt.strftime("%d/%m/%Y"))
can_xem = ra[ra["Trạng thái"] == "Cần xem"][["Mã TU", "Phòng", "Họ tên",
                                            "Ghi chú"]].fillna("")
ghi_chu = pd.DataFrame({"Mục": ["Yêu cầu", "Ngày báo cáo", "Phiên bản"]
                        + [f"Hỏi: {h}" for h, _ in CAU_HOI]
                        + [f"Quy tắc {i}" for i in range(1, len(QUY_TAC) + 1)],
                        "Nội dung": [YEU_CAU_BANG_LOI, NGAY_BAO_CAO,
                                     "ban_3.py (10/10 trường hợp mẫu đạt)"]
                        + [t for _, t in CAU_HOI] + QUY_TAC})

FILE_RA = "bao_cao_tam_ung_qua_han.xlsx"
with pd.ExcelWriter(FILE_RA, engine="openpyxl") as w:
    for ten, bang in [("Theo phòng", theo_phong), ("Chi tiết quá hạn", chi_tiet),
                      ("Cần xem", can_xem), ("Ghi chú", ghi_chu)]:
        bang.to_excel(w, sheet_name=ten, index=False)
        ws = w.sheets[ten]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for o in ws[1]:
            o.font = Font(bold=True, color="FFFFFF")
            o.fill = PatternFill("solid", fgColor="1F6F54")
        for cot in ws.columns:
            rong = max(len(str(o.value or "")) for o in cot)
            ws.column_dimensions[cot[0].column_letter].width = min(rong + 2, 70)
            if str(cot[0].value).startswith(("Tiền", "Số tiền", "Đã hoàn",
                                             "Còn phải")):
                for o in cot[1:]:
                    o.number_format = "#,##0"

tien = lambda x: f"{x:,.0f}".replace(",", ".")
print(f"Đã ghi {FILE_RA} (dùng ban_3.py, ngày báo cáo {NGAY_BAO_CAO})")
print(f"  Quá hạn: {len(qua)} khoản, {tien(qua['Còn phải hoàn'].sum())} đồng"
      f" còn phải hoàn")
print(f"  Cần xem: {len(can_xem)} dòng")
for g, n in can_xem["Ghi chú"].value_counts().items():
    print(f"    - {g}: {n}")
print("Theo phòng:")
for _, r in theo_phong.iterrows():
    print(f"  {r['Phòng']:<12}{r['Số khoản quá hạn']:>3} khoản"
          f"{tien(r['Tiền còn phải hoàn']):>14} đồng"
          f"   lâu nhất {r['Quá hạn lâu nhất (ngày)']:>3} ngày")
