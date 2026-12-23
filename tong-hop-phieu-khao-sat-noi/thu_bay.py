"""Hai cái bẫy khi tổng hợp khảo sát, thử trên chính dữ liệu đã làm sạch:
1) tách ô hộp kiểm theo dấu phẩy; 2) coi ô thang điểm bỏ trống là 0."""
import pandas as pd

import cau_hinh as ch
from tong_hop import doc_phieu, lam_sach, so, tach_lua_chon

nhan_su = pd.read_csv(ch.FILE_NHAN_SU, dtype=str)
df, _, _ = lam_sach(doc_phieu(ch.FILE_KHAO_SAT), nhan_su)

print("Bẫy 1: tách ô hộp kiểm theo dấu phẩy")
co_phay = df["chu_de"][df["chu_de"].str.contains("Word, Excel")]
o = min(co_phay[co_phay.str.count(", ") >= 2], key=len)   # một ô ngắn
print(f"  Ô gốc: {o}")
print("  Tách theo dấu phẩy:")
for x in o.split(", "):
    print(f"    [{x}]")
print("  Tách theo danh sách lựa chọn:")
for x in tach_lua_chon(o):
    print(f"    [{x}]")
vo = df["chu_de"].str.split(", ").explode()
dung = df["chu_de"].map(tach_lua_chon).explode()
khac = dung.str.startswith("Khác: ").sum()
print(f"  Số 'lựa chọn' khác nhau: tách vội {vo.nunique()}, đúng "
      f"{dung.nunique()} (5 trên Form + {dung.nunique() - 5} kiểu tự ghi)")
print(f"  Ô Khác tự ghi: {khac} lượt, gom thành dòng 'Khác (tự ghi)'")
tin_hoc = ch.LUA_CHON_DAO_TAO[0]
print(f"  Số người chọn tin học văn phòng: tách vội "
      f"{(vo == tin_hoc).sum()}, đúng {(dung == tin_hoc).sum()}")

print("Bẫy 2: coi ô bỏ trống là 0 điểm (câu cơ hội đào tạo)")
c = df["dao_tao"]
print(f"  {c.isna().sum()} ô trống / {len(c)} phiếu")
print(f"  Điểm TB nếu điền 0: {so(c.fillna(0).mean(), 2)}   "
      f"bỏ qua ô trống: {so(c.mean(), 2)}")
print(f"  Điểm thấp nhất có thể chọn trên Form là 1, nên 0 là điểm không có thật")
