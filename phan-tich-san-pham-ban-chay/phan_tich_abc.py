"""Phân tích ABC hàng hóa theo doanh thu, ghi ra file Excel.

Chạy:  python phan_tich_abc.py  [file đơn hàng .csv]
"""
import sys

import pandas as pd

import cau_hinh as ch
from abc_ham import (cong_theo_ma, doc_danh_muc, doc_don, loc_don,
                     phan_loai_abc, so, tom_tat)
from xuat_excel import ghi_excel

duong_dan = sys.argv[1] if len(sys.argv) > 1 else ch.FILE_DON
print(f"Ngưỡng: A đến {ch.NGUONG_A:.0%} doanh thu lũy kế, "
      f"B đến {ch.NGUONG_B:.0%}, còn lại là C")
dm = doc_danh_muc()
df = doc_don(duong_dan)
print(f"Đọc {duong_dan}: {so(len(df))} dòng, "
      f"{so(df['ma_don'].nunique())} đơn")
don, bo = loc_don(df, dm)
print("Bỏ " + ", ".join(f"{so(n)} dòng {t.lower()}" for t, n in bo.items()))
print(f"Giữ {so(len(don))} dòng giao thành công, "
      f"doanh thu {so(don['doanh_thu'].sum())} đồng")

# PHÂN LOẠI VÀ TÍNH SỐ THÁNG TỒN KHO
b = phan_loai_abc(cong_theo_ma(don, dm), "doanh_thu")
ban_thang = b["sl_ban"] / ch.SO_THANG
b["thang_ton"] = (b["ton_kho"] / ban_thang.replace(0, float("nan"))).round(1)
b["goi_y"] = b["nhom"].map(ch.GOI_Y)
can_xem = b[(b["nhom"].isin(["C", ch.KHONG_BAN])) &
            ~(b["thang_ton"] <= ch.THANG_TON_CAN_XEM)]   # NaN = chưa bán

# IN TÓM TẮT THEO NHÓM
t = tom_tat(b)
print(f"--- Kết quả {ch.KY}, {len(b)} mã hàng ---")
print(f"{'Nhóm':<10}{'Số mã':>6}{'% mã':>8}{'Doanh thu':>15}{'% DT':>8}"
      f"{'Giá trị tồn':>14}{'% tồn':>8}")
for nhom, r in t.iterrows():
    print(f"{nhom:<10}{so(r.so_ma):>6}{so(r.pt_so_ma * 100, 1) + '%':>8}"
          f"{so(r.gia_tri):>15}{so(r.pt_gia_tri * 100, 1) + '%':>8}"
          f"{so(r.gia_tri_ton):>14}{so(r.pt_gia_tri_ton * 100, 1) + '%':>8}")
print(f"Cần xem lại (nhóm C hoặc không bán, tồn quá "
      f"{ch.THANG_TON_CAN_XEM} tháng): {len(can_xem)} mã,")
print(f"  giá trị tồn theo giá vốn {so(can_xem['gia_tri_ton'].sum())} đồng")

# GHI EXCEL: 4 SHEET
TEN_COT = {"hang": "Hạng", "ma_sp": "Mã SP", "ten_sp": "Tên sản phẩm",
           "nhom_hang": "Nhóm hàng", "sl_ban": "SL bán", "so_don": "Số đơn",
           "doanh_thu": "Doanh thu", "ty_trong": "% doanh thu",
           "luy_ke": "% lũy kế", "nhom": "Nhóm ABC", "ton_kho": "Tồn kho",
           "gia_tri_ton": "Giá trị tồn", "thang_ton": "Số tháng tồn",
           "goi_y": "Gợi ý"}
abc = b[list(TEN_COT)].rename(columns=TEN_COT)
tt = t.reset_index().rename(columns={
    "nhom": "Nhóm ABC", "so_ma": "Số mã", "pt_so_ma": "% số mã",
    "gia_tri": "Doanh thu", "pt_gia_tri": "% doanh thu",
    "gia_tri_ton": "Giá trị tồn", "pt_gia_tri_ton": "% giá trị tồn"})
ghi_chu = pd.DataFrame({"Mục": ["Dữ liệu", "Chỉ tính", "Ngưỡng", "Giá trị tồn",
                                "Số tháng tồn", "Lưu ý"], "Nội dung": [
    f"{duong_dan}, kỳ {ch.KY}",
    "đơn có trạng thái: " + ", ".join(ch.TRANG_THAI_TINH),
    f"A: lũy kế đến {ch.NGUONG_A:.0%}, B: đến {ch.NGUONG_B:.0%}, "
    "mã vượt ngưỡng tính vào nhóm trên",
    "tồn kho cuối kỳ x giá vốn",
    f"tồn kho / số lượng bán trung bình mỗi tháng ({ch.SO_THANG} tháng)",
    "Gợi ý chỉ là điểm bắt đầu, không phải quyết định tự động."]})
cac_sheet = {"Phân loại ABC": abc, "Tóm tắt": tt,
             "Cần xem lại": abc[abc["Mã SP"].isin(can_xem["ma_sp"])],
             "Ghi chú": ghi_chu}
ten_file = f"phan_tich_abc_{ch.KY.replace('/', '_')}.xlsx"
ghi_excel(ten_file, cac_sheet)
print(f"Đã ghi {ten_file}, gồm {len(cac_sheet)} sheet:")
print("  " + ", ".join(cac_sheet))
