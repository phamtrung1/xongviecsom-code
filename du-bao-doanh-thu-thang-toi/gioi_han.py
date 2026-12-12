"""Ba giới hạn thật của trung bình trượt, đo trên chính dữ liệu giả lập."""
import pandas as pd

import cau_hinh as ch
import ham_du_bao as hd
from tien_ich import so, trieu

s = hd.doc_file(ch.FILE_DU_LIEU)
tb3 = hd.chay_lai(s, hd.CACH["TB trượt 3 tháng"])
lech = (s.loc[tb3.index] - tb3) / s.loc[tb3.index] * 100   # % so với thực tế

# 1. MÙA VỤ: SAI LỆCH THEO THÁNG DƯƠNG LỊCH
print("1) Mùa vụ: sai lệch % của TB 3 tháng (thực tế so với dự báo)")
for ten, nhom in [("Tháng 12", lech[lech.index.month == 12]),
                  ("Tháng 2", lech[lech.index.month == 2]),
                  ("Các tháng còn lại", lech[~lech.index.month.isin([12, 2])])]:
    print(f"  {ten:<19}{so(nhom.mean(), 1):>7}%  ({len(nhom)} tháng)")
for t in lech[lech.index.month == 12].index:
    print(f"  {t:%m/%Y}: thực tế {trieu(s[t])}, dự báo {trieu(tb3[t])} "
          "triệu đồng")

# 2. THÁNG ĐỘT BIẾN: ĐỢT XẢ KHO 06/2025 KÉO DỰ BÁO CÁC THÁNG SAU
print("\n2) Tháng đột biến: dự báo cho 07/2025 sau đợt xả kho 06/2025")
t = pd.Timestamp("2025-07-01")
lich_su = s[s.index < t]
trung_vi = lich_su.tail(3).median()
print(f"  Thực tế 07/2025        : {trieu(s[t])} triệu đồng")
print(f"  TB 3 tháng (có 06/2025): {trieu(tb3[t])} triệu đồng, "
      f"lệch {so((s[t] - tb3[t]) / s[t] * 100, 1)}%")
print(f"  Trung vị 3 tháng       : {trieu(trung_vi)} triệu đồng, "
      f"lệch {so((s[t] - trung_vi) / s[t] * 100, 1)}%")
tv_tat_ca = hd.chay_lai(s, lambda h: h.tail(3).median())
print("  Cả quá khứ, sai số trung bình: "
      f"TB {so(hd.do_sai_so(s, tb3)['mape'], 1)}%, "
      f"trung vị {so(hd.do_sai_so(s, tv_tat_ca)['mape'], 1)}%")

# 3. DỰ BÁO XA: LẤY DỰ BÁO LÀM DỮ LIỆU CHO THÁNG SAU NỮA
print("\n3) Dự báo 3 tháng liền bằng cách lấy dự báo làm dữ liệu")
tam = s.astype(float)
for _ in range(3):
    thang = tam.index[-1] + pd.offsets.MonthBegin(1)
    tam[thang] = tam.tail(ch.CUA_SO).mean()
    cung_ky = s.get(thang - pd.DateOffset(years=1))
    ghi = (f", cùng kỳ năm ngoái {trieu(cung_ky)} "
           f"({so((tam[thang] / cung_ky - 1) * 100, 1)}%)"
           if cung_ky is not None else "")
    print(f"  {thang:%m/%Y}: {trieu(tam[thang])} triệu đồng{ghi}")
