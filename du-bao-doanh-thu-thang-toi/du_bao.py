"""Dự báo doanh thu tháng tới bằng trung bình trượt, có chạy lại quá khứ.

Chạy:  python du_bao.py  [đường dẫn file csv]
"""
import sys

import pandas as pd

import cau_hinh as ch
import ham_du_bao as hd
from tien_ich import so, trieu
from xuat_excel import ghi_excel

duong_dan = sys.argv[1] if len(sys.argv) > 1 else ch.FILE_DU_LIEU
s = hd.doc_file(duong_dan)
print(f"Đọc {duong_dan}: {len(s)} tháng, "
      f"{s.index[0]:%m/%Y} - {s.index[-1]:%m/%Y}")
print("Kiểm tra: đủ tháng liên tục, không trùng, toàn số nguyên dương")

# 1. DỰ BÁO THÁNG TỚI = TRUNG BÌNH K THÁNG GẦN NHẤT
thang_toi = s.index[-1] + pd.offsets.MonthBegin(1)
gan_nhat = s.tail(ch.CUA_SO)
du_bao = gan_nhat.mean()
print(f"\nDự báo {thang_toi:%m/%Y} bằng trung bình trượt {ch.CUA_SO} tháng:")
for t, v in gan_nhat.items():
    print(f"  {t:%m/%Y}: {trieu(v)} triệu đồng")
print(f"  Trung bình = {trieu(du_bao)} triệu đồng")

# 2. CHẠY LẠI QUÁ KHỨ: MỖI THÁNG CHỈ DÙNG DỮ LIỆU TRƯỚC ĐÓ
tt = {ten: hd.chay_lai(s, f) for ten, f in hd.CACH.items()}
dau, cuoi = tt["TB trượt 3 tháng"].index[[0, -1]]
print(f"\nChạy lại quá khứ: {len(tt['TB trượt 3 tháng'])} tháng, "
      f"{dau:%m/%Y} - {cuoi:%m/%Y}")
print(f"  {'Cách dự báo':<20}{'Sai số':>8}{'MAE':>10}{'Lệch TB':>11}")
print(f"  {'':<20}{'(%)':>8}{'(triệu)':>10}{'(triệu)':>11}")
bang_ss = []
for ten, kq in tt.items():
    e = hd.do_sai_so(s, kq)
    bang_ss.append([ten, round(e["mape"], 1), round(e["mae"] / 1e6, 1),
                    round(e["lech"] / 1e6, 1)])
    print(f"  {ten:<20}{so(e['mape'], 1):>8}{trieu(e['mae']):>10}"
          f"{trieu(e['lech']):>11}")

# 3. KHOẢNG THAM KHẢO TỪ ĐỘ LỆCH SAI SỐ CỦA CHÍNH PHƯƠNG PHÁP NÀY
bt = tt[f"TB trượt {ch.CUA_SO} tháng"]
sai = s.loc[bt.index] - bt
do_lech = sai.std()
print(f"\nKhoảng tham khảo cho {thang_toi:%m/%Y} (± 1 độ lệch chuẩn sai số):")
print(f"  {trieu(du_bao - do_lech)} đến {trieu(du_bao + do_lech)} "
      "triệu đồng")
print("  (khoảng thô để hình dung, không phải khoảng tin cậy thống kê)")

# 4. GHI EXCEL
bang = pd.DataFrame({"Tháng": s.index.strftime("%m/%Y"),
                     "Doanh thu thực tế (đồng)": s.to_numpy()})
bang["Dự báo TB trượt (đồng)"] = bt.reindex(s.index).round().to_numpy()
bang["Sai lệch (đồng)"] = bang["Doanh thu thực tế (đồng)"] - bang.iloc[:, 2]
bang["Sai lệch %"] = (bang["Sai lệch (đồng)"]
                      / bang["Doanh thu thực tế (đồng)"] * 100).round(1)
them = {"Tháng": thang_toi.strftime("%m/%Y"),
        "Dự báo TB trượt (đồng)": round(du_bao)}
bang = pd.concat([bang, pd.DataFrame([them])], ignore_index=True)
so_sanh = pd.DataFrame(bang_ss, columns=["Cách dự báo", "Sai số %",
                                         "MAE (triệu đồng)",
                                         "Lệch trung bình (triệu đồng)"])
ghi_chu = pd.DataFrame([
    ["Phương pháp", f"Trung bình {ch.CUA_SO} tháng gần nhất"],
    ["Dữ liệu", f"{len(s)} tháng, {s.index[0]:%m/%Y} - {s.index[-1]:%m/%Y}"],
    ["Sai lệch", "Dương: thực tế cao hơn dự báo"],
    ["Giới hạn", "Chậm khi nền tăng, không thấy mùa vụ, nhạy với tháng đột biến"],
], columns=["Mục", "Nội dung"])
ghi_excel(ch.FILE_KET_QUA, {"Dự báo": bang, "So sánh cách dự báo": so_sanh,
                            "Ghi chú": ghi_chu})
print(f"\nĐã ghi {ch.FILE_KET_QUA}: 3 sheet (Dự báo, So sánh cách dự báo, "
      "Ghi chú)")
