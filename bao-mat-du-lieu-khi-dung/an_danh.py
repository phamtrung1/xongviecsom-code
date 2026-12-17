"""Tạo bản an toàn hơn để dán vào chatbot: bỏ cột nhạy cảm, thay giá trị bằng mã,
giữ bảng tra ngược ở máy mình để dán kết quả về sau."""
import json
import re

import pandas as pd

from quy_tac import TEN_CO_CHUC_DANH, loai_theo_ten_cot, quet_o

BO_COT = {"Điện thoại", "Email"}           # bỏ hẳn, vì phân tích không cần
NHAN = {"Số điện thoại": "SĐT", "Email": "EMAIL", "CCCD": "CCCD",
        "Số tài khoản": "STK", "Mã số thuế": "MST", "Mật khẩu / khóa API": "BÍ MẬT"}

df = pd.read_csv("du_lieu/khach_hang.csv", dtype=str, keep_default_na=False)
tra_nguoc: dict[str, str] = {}              # mã -> giá trị thật (chỉ giữ ở máy mình)
dem_ma: dict[str, int] = {}


def ma_hoa(nhan: str, gia_tri: str) -> str:
    for m, g in tra_nguoc.items():
        if g == gia_tri and m.startswith(f"[{nhan} "):
            return m
    dem_ma[nhan] = dem_ma.get(nhan, 0) + 1
    m = f"[{nhan} {dem_ma[nhan]:02d}]"
    tra_nguoc[m] = gia_tri
    return m


def che_o(van_ban: str, ten_biet: dict[str, str]) -> str:
    for ten, ma in ten_biet.items():        # 1) tên đã biết từ cột Họ tên
        van_ban = van_ban.replace(ten, ma)
    for loai, a, b in reversed(quet_o(van_ban)):   # 2) theo quy tắc, che từ cuối lên
        van_ban = van_ban[:a] + ma_hoa(NHAN[loai], van_ban[a:b]) + van_ban[b:]
    for m in reversed(list(TEN_CO_CHUC_DANH.finditer(van_ban))):  # 3) phỏng đoán
        a, b = m.span("v")
        van_ban = van_ban[:a] + ma_hoa("TÊN", van_ban[a:b]) + van_ban[b:]
    return van_ban


bo = [c for c in df.columns if c in BO_COT or loai_theo_ten_cot(c)]
ten_biet = {}
for ten in df["Họ tên"]:
    ten_biet[ten] = ma_hoa("TÊN", ten)
moi = df.drop(columns=bo).copy()
moi["Họ tên"] = df["Họ tên"].map(ten_biet)
moi["Ghi chú"] = df["Ghi chú"].map(lambda t: che_o(t, ten_biet))
moi.to_csv("gui_ai.csv", index=False, encoding="utf-8")
json.dump(tra_nguoc, open("bang_ma_hoa.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

print(f"Bỏ {len(bo)} cột: " + ", ".join(bo))
print(f"Còn {len(moi.columns)} cột: " + ", ".join(moi.columns))
print(f"Ghi vào gui_ai.csv ({len(moi)} dòng) và bang_ma_hoa.json")
print("Số mã đã tạo, theo loại:")
for nhan, n in dem_ma.items():
    print(f"  {nhan:<10}{n:>4}")
print("bang_ma_hoa.json chứa giá trị thật: KHÔNG gửi, chỉ giữ ở máy mình")

# Ví dụ trước/sau trên dòng đầu có số điện thoại trong ghi chú
i = next(i for i, t in df["Ghi chú"].items() if "Gọi" in t)
print(f"Ví dụ dòng {i + 2} của file:")
print("  Trước:", df.at[i, "Ghi chú"])
print("  Sau:  ", moi.at[i, "Ghi chú"])

# Dán kết quả từ chatbot về: đổi mã thành giá trị thật, ngay trên máy mình
tra_loi = (f"Nên gọi lại {moi.at[i, 'Họ tên']} trước 17 giờ, "
           f"số trong ghi chú là {re.search(r'\[SĐT \d+\]', moi.at[i, 'Ghi chú']).group()}.")
khoi_phuc = tra_loi
for m, g in tra_nguoc.items():
    khoi_phuc = khoi_phuc.replace(m, g)
print("Câu trả lời mẫu tự viết (không phải từ chatbot thật):")
print("  Có mã :", tra_loi)
print("  Khôi phục:", khoi_phuc)

# Giới hạn thật: tên người không có chức danh đi trước thì không phát hiện được
dap_an = json.load(open("du_lieu/dap_an_cai_san.json", encoding="utf-8"))
con_sot = [x for x in dap_an["ten_ngoai"]
           if re.search(rf"\b{x['ten']}\b", moi.at[x["dong"], "Ghi chú"])]
tong = len(dap_an["ten_ngoai"])
print(f"Tên người ngoài bảng đã cài: {tong}, sau khi che còn sót: {len(con_sot)}")
if con_sot:
    x = con_sot[0]
    print(f"  Ví dụ dòng {x['dong'] + 2}:", moi.at[x["dong"], "Ghi chú"])
