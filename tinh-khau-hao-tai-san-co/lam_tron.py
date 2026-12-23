"""So sánh hai cách làm tròn trên toàn bộ thời gian khấu hao của từng tài sản.

Cách A: làm tròn mức tháng rồi nhân cho đủ số tháng (cách hay gõ trong Excel).
Cách B (script): tính lũy kế rồi làm tròn, mức tháng = lũy kế trừ tháng trước.
"""
import quy_dinh as qd
from khau_hao import doc_file, muc_thang, tach_duoi_nguong, vn

bang, _ = tach_duoi_nguong(doc_file("du_lieu/ds_tai_san_2026.csv"))
bang = bang.assign(ngay_tl=None)          # xét trọn đời tài sản, bỏ thanh lý
lech_a, lech_b, vi_du = [], 0, []
for r in bang.itertuples():
    n = int(r.so_nam) * 12
    a = round(r.gia_tri / n) * n - r.gia_tri         # tổng cách A - nguyên giá
    y, m, b = r.ngay_sd.year, r.ngay_sd.month, 0
    for _ in range(n + 1):                            # +1: tháng lẻ cuối cùng
        b += muc_thang(r, y, m)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    lech_b += b != r.gia_tri
    if a:
        lech_a.append(a)
        vi_du.append((abs(a), r.ma, r.gia_tri, n, a))
print(f"Xét {len(bang)} tài sản, cộng mọi tháng trong suốt thời gian khấu hao")
print(f"Cách A, làm tròn mức tháng: {len(lech_a)} tài sản lệch nguyên giá")
print(f"  thừa {sum(x > 0 for x in lech_a)} tài sản, tổng "
      f"{vn(sum(x for x in lech_a if x > 0))} đồng")
print(f"  thiếu {sum(x < 0 for x in lech_a)} tài sản, tổng "
      f"{vn(-sum(x for x in lech_a if x < 0))} đồng")
print(f"Cách B, lũy kế rồi làm tròn: {lech_b} tài sản lệch")
print("Ví dụ lệch nhiều nhất ở cách A:")
for _, ma, gia, n, a in sorted(vi_du, reverse=True)[:3]:
    print(f"  {ma}: {vn(gia)} / {n} tháng, cộng lại "
          f"{'thừa' if a > 0 else 'thiếu'} {vn(abs(a))} đồng")
print(f"(Chỉ là chênh lệch làm tròn; năm {qd.NAM} vẫn tính theo cách B.)")
