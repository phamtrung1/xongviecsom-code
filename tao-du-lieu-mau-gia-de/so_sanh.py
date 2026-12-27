"""So file giả với file thật (chạy trên máy mình, trước khi gửi bất cứ thứ gì).

1) Khuôn có giống không: cùng cột, cùng kiểu, tỉ lệ ô trống gần nhau.
2) Có rò rỉ không: giá trị nào của cột nhạy cảm trong file thật xuất hiện
   ở BẤT KỲ ô nào của file giả thì báo ra.
3) Dữ liệu giả có chỗ nào vô lý không.
"""
import pandas as pd

THAT = "du_lieu_that/nhan_su_T11_2026.xlsx"
GIA = "du_lieu_gia/nhan_su_GIA.xlsx"
NHAY_CAM = ["Họ tên", "CCCD", "Điện thoại", "Số tài khoản", "Ghi chú"]
t = pd.read_excel(THAT, dtype=object)
g = pd.read_excel(GIA, dtype=object)

print(f"File thật: {len(t)} dòng · File giả: {len(g)} dòng")
print("1) Khuôn:", "cùng tên và thứ tự cột" if list(t.columns) == list(
    g.columns) else "KHÁC CỘT")
TEN_KIEU = {"int": "số", "float": "số", "str": "chữ", "datetime": "ngày",
            "Timestamp": "ngày"}


def kieu(s):                  # các kiểu có trong cột, ví dụ "số + chữ"
    co = {TEN_KIEU.get(type(v).__name__, "khác") for v in s.dropna()}
    return " + ".join(sorted(co)) or "-"


dong = []
for c in t.columns:
    dong.append([c, kieu(t[c]), kieu(g[c]), f"{t[c].isna().mean():.0%}",
                 f"{g[c].isna().mean():.0%}"])
bang = pd.DataFrame(dong, columns=["Cột", "Kiểu (thật)", "Kiểu (giả)",
                                   "Trống (thật)", "Trống (giả)"])
dang_chu_y = bang["Kiểu (thật)"].str.contains(r"\+") | (bang["Trống (thật)"]
                                                        != "0%")
pd.concat([bang[dang_chu_y], bang[~dang_chu_y]]).to_csv(   # cột đáng chú ý
    "so_sanh_khuon.csv", index=False)                       # lên đầu bảng
lech = bang[bang["Kiểu (thật)"] != bang["Kiểu (giả)"]]
print(f"   Kiểu dữ liệu khớp {len(bang) - len(lech)}/{len(bang)} cột")
for _, r in bang[dang_chu_y].iterrows():
    print(f"   {r['Cột']:<16}{r['Kiểu (thật)']:<10}trống {r['Trống (thật)']:>4}"
          f" thật / {r['Trống (giả)']:>4} giả")
for _, r in lech.iterrows():
    print(f"   Lệch: {r['Cột']} (thật: {r['Kiểu (thật)']}, "
          f"giả: {r['Kiểu (giả)']})")

print("2) Rò rỉ: giá trị nhạy cảm của file thật có trong file giả không?")
tat_ca_o_gia = set(g.astype(str).to_numpy().ravel())
tong = 0
for c in NHAY_CAM:
    gia_tri = set(t[c].dropna().astype(str))
    trung = gia_tri & tat_ca_o_gia
    tong += len(trung)
    print(f"   {c:<14}{len(gia_tri):>4} giá trị thật -> {len(trung)} trùng")
print(f"   Tổng: {tong} giá trị nhạy cảm lọt sang file giả")

print("3) Chỗ vô lý trong file giả:")
vao = pd.to_datetime(g["Ngày vào làm"])
het = pd.to_datetime(g["Ngày hết hạn HĐ"])
vl = (het < vao).sum()
print(f"   Hết hạn HĐ trước ngày vào làm: {vl}/{het.notna().sum()} dòng")
kxd = ((g["Loại HĐ"] == "Không xác định thời hạn") & het.notna()).sum()
print(f"   HĐ không thời hạn mà có ngày hết hạn: {kxd} dòng")
