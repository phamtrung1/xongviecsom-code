"""Mở file gốc xem y nguyên, rồi thử cách xóa trùng mặc định của pandas."""
import json

import pandas as pd

bang = pd.read_excel("danh_ba_khach_hang.xlsx", dtype=str).fillna("")
print(f"File gốc: {len(bang)} dòng. Năm dòng đầu, giá trị nguyên bản (repr):")
for _, r in bang.head(5).iterrows():
    print(f"  {r['Mã KH']} {r['Họ tên']!r} {r['SĐT']!r}")

# Đếm các ô "nhìn giống nhau nhưng khác nhau"
ten = bang["Họ tên"]
thua = (ten != ten.map(lambda s: " ".join(s.split()))).sum()
viet_hoa = ((ten == ten.str.upper()) | (ten == ten.str.lower())).sum()
sdt = bang["SĐT"]
la_so = sdt.str.fullmatch(r"\d{9}").sum()
co_ky_hieu = sdt.str.contains(r"[+.\s]").sum()
print("Soi từng cột:")
print(f"  Tên thừa dấu cách (đầu, cuối, đôi): {thua}")
print(f"  Tên viết hoa hết hoặc thường hết:   {viet_hoa}")
print(f"  SĐT chỉ 9 chữ số (mất số 0 đầu):   {la_so}")
print(f"  SĐT có dấu cộng, chấm hoặc cách:    {co_ky_hieu}")

# Cách xóa trùng mặc định của pandas
con = bang.drop_duplicates()
print(f"drop_duplicates(): {len(bang)} -> {len(con)} dòng, xóa {len(bang) - len(con)}")
theo_ten = bang.drop_duplicates(subset=["Họ tên"], keep="first")
print(f"drop_duplicates(subset=Họ tên): xóa {len(bang) - len(theo_ten)} dòng")

# Đối chiếu đáp án lúc tạo dữ liệu: trong số đó có xóa nhầm người khác không?
nguoi = [d["nguoi"] for d in json.load(open("dap_an.json"))]
dong_dau = bang.reset_index().drop_duplicates("Họ tên").set_index("Họ tên")["index"]
xoa_nham = sum(1 for i, ten_i in enumerate(bang["Họ tên"])
               if dong_dau[ten_i] != i and nguoi[dong_dau[ten_i]] != nguoi[i])
print(f"  Trong đó xóa nhầm người khác (theo đáp án): {xoa_nham} dòng")
