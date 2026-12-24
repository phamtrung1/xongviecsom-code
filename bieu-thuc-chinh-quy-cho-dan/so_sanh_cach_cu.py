"""So sánh cách tìm đơn giản (mẫu ngây thơ) với bộ mẫu regex của video,
chấm trên cả 480 dòng bằng file đáp án lúc tạo dữ liệu."""
import re

import pandas as pd

from mau_regex import tach

df = pd.read_excel("du_lieu/nhat_ky_cskh_T11_2026.xlsx", dtype={"Ghi chú": str})
da = pd.read_csv("du_lieu/dap_an.csv", dtype=str, keep_default_na=False)


def ngay_tho(o):
    """Cách nhiều người thử đầu tiên: mỗi trường một mẫu thật ngắn."""
    return {"Mã đơn": ", ".join(re.findall(r"DH\d{6}", o)),
            "SĐT": ", ".join(re.findall(r"0\d{9}", o)),
            "Email": ", ".join(re.findall(r"\S+@\S+", o)),
            "Hủy": "có" if "hủy" in o else ""}


tho = pd.DataFrame(df["Ghi chú"].map(ngay_tho).tolist())
moi = pd.DataFrame(df["Ghi chú"].map(tach).tolist())
N = len(df)
print(f"Chấm trên {N} dòng ghi chú (số dòng tách ĐÚNG so với đáp án)")
print(f"  {'Trường':<8}{'Mẫu ngây thơ':>16}{'Bộ mẫu regex':>16}")
tat_ca_tho = tat_ca_moi = pd.Series(True, index=df.index)
for cot in ["Mã đơn", "SĐT", "Email", "Hủy"]:
    a, b = tho[cot] == da[cot], moi[cot] == da[cot]
    tat_ca_tho, tat_ca_moi = tat_ca_tho & a, tat_ca_moi & b
    print(f"  {cot:<8}{f'{a.sum()}/{N}':>16}{f'{b.sum()}/{N}':>16}")
print(f"  {'Cả 4':<8}{f'{tat_ca_tho.sum()}/{N}':>16}{f'{tat_ca_moi.sum()}/{N}':>16}")

print("Mẫu ngây thơ sai ở đâu:")
mst_nham = sum(any(s in m for s in t.split(", ") if s)
               for t, m in zip(tho["SĐT"], da["MST"]) if m)
print(f"  Nhận nhầm mã số thuế thành SĐT        : {mst_nham} dòng")
dinh = sum(e[-1] in ".,)" or e[0] == "(" for t in tho["Email"]
           for e in t.split(", ") if e)
print(f"  Email dính dấu chấm, phẩy, ngoặc      : {dinh} địa chỉ")
bo_sot = ((tho["SĐT"] == "") & (da["SĐT"] != "")).sum()
print(f"  Có SĐT nhưng không tìm thấy số nào    : {bo_sot} dòng")
