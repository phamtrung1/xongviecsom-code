"""Tạo 2 file bảng giá GIẢ LẬP của một nhà cung cấp văn phòng phẩm giả định:
bản tháng 11 (cũ) và bản tháng 12 (mới), để thử script so sánh 2 file Excel.

Dữ liệu tổng hợp, seed cố định 2026, chạy lại luôn ra đúng các con số.
Bản mới vừa có thay đổi THẬT (thêm mã, bỏ mã, đổi giá, đổi tên, đổi đơn vị
tính), vừa có những khác biệt "giả" hay gặp ngoài đời: đảo thứ tự dòng,
đổi thứ tự cột, giá lưu dạng chữ, dấu cách thừa, mã hàng viết thường,
chữ tiếng Việt gõ bằng bảng mã Unicode tổ hợp.
"""
import random
import unicodedata
from pathlib import Path

import pandas as pd

rd = random.Random(2026)

NHOM = {  # nhóm hàng: (đơn vị tính, các loại hàng, các quy cách)
    "Giấy in ấn": ("Ram", ["Giấy in A4", "Giấy in A3", "Giấy in A5",
                           "Giấy photo màu A4", "Giấy bìa cứng A4"],
                   ["60gsm", "70gsm", "80gsm", "100gsm", "màu kem",
                    "màu xanh nhạt", "màu hồng nhạt"]),
    "Bút viết": ("Hộp", ["Bút bi", "Bút gel", "Bút dạ quang", "Bút lông bảng",
                         "Bút ký", "Bút chì gỗ"],
                 ["mực xanh", "mực đen", "mực đỏ", "ngòi 0,5mm",
                  "ngòi 0,7mm", "vỏ trong", "loại bấm"]),
    "File, bìa hồ sơ": ("Cái", ["Bìa còng", "Bìa lá", "Bìa nút", "Bìa trình ký",
                                "Túi hồ sơ", "Kẹp file"],
                        ["khổ A4", "khổ F4", "gáy 5cm", "gáy 7cm", "màu xanh",
                         "màu đỏ", "màu vàng"]),
    "Băng keo, keo dán": ("Cuộn", ["Băng keo trong", "Băng keo đục",
                                   "Băng keo giấy", "Băng keo hai mặt",
                                   "Keo dán giấy"],
                          ["rộng 1,2cm", "rộng 2,4cm", "rộng 4,8cm",
                           "dài 50m", "dài 100m", "loại dày"]),
    "Dụng cụ văn phòng": ("Cái", ["Kéo văn phòng", "Dao rọc giấy", "Bấm kim",
                                  "Gỡ kim", "Thước kẻ", "Khay tài liệu",
                                  "Hộp cắm bút"],
                          ["cỡ nhỏ", "cỡ vừa", "cỡ lớn", "loại nhựa",
                           "loại sắt", "loại 3 tầng"]),
    "Mực, vật tư máy in": ("Hộp", ["Mực in laser", "Mực máy photo",
                                   "Hộp mực màu", "Ruy băng máy in",
                                   "Trống máy in"],
                           ["đen", "xanh", "đỏ", "vàng", "loại 1.500 trang",
                            "loại 3.000 trang"]),
}
GIA_GOC = {"Giấy in ấn": (45, 160), "Bút viết": (20, 180),
           "File, bìa hồ sơ": (3, 95), "Băng keo, keo dán": (6, 60),
           "Dụng cụ văn phòng": (8, 220), "Mực, vật tư máy in": (180, 1450)}

hang = []                                   # mọi mặt hàng có thể có
for nhom, (dvt, loai, quy_cach) in NHOM.items():
    for a in loai:
        for b in quy_cach:
            lo, hi = GIA_GOC[nhom]
            gia = rd.randint(lo * 2, hi * 2) * 500      # bội số 500 đồng
            hang.append({"Tên hàng": f"{a} {b}", "ĐVT": dvt,
                         "Nhóm hàng": nhom, "Đơn giá": gia})
rd.shuffle(hang)
N_CU, N_THEM = 196, 13                      # có 221 mặt hàng để chọn
cu_ds, them_ds = hang[:N_CU], hang[N_CU:N_CU + N_THEM]
so_ma = rd.sample(range(1001, 9999), N_CU + N_THEM)
for h, so in zip(cu_ds + them_ds, so_ma):
    h["Mã hàng"] = f"VPP{so}"

COT_CU = ["Mã hàng", "Tên hàng", "ĐVT", "Nhóm hàng", "Đơn giá"]
cu = pd.DataFrame(cu_ds)[COT_CU].sort_values("Mã hàng", ignore_index=True)

# ---- Bản tháng 12: thay đổi THẬT
moi = cu.copy()
ma = list(moi["Mã hàng"])
rd.shuffle(ma)
bo = ma[:11]                                   # nhà cung cấp ngừng bán
doi_ma = ma[11:13]                             # cùng hàng, đổi mã mới
doi_gia = ma[13:39]                            # 26 mã đổi giá
doi_ten = ma[39:44]                            # 5 mã đổi tên (quy cách)
doi_dvt = ma[44:47]                            # 3 mã đổi đơn vị tính
doi_gia_ten = ma[47:49]                        # 2 mã đổi cả giá lẫn tên
lon = doi_gia[:3]                              # 3 mã tăng giá mạnh
i = moi.set_index("Mã hàng").index
for m in doi_gia + doi_gia_ten:
    k = i.get_loc(m)
    pt = rd.uniform(0.22, 0.35) if m in lon else rd.choice(
        [-1, 1, 1, 1]) * rd.uniform(0.03, 0.12)
    moi.loc[k, "Đơn giá"] = int(round(moi.loc[k, "Đơn giá"] * (1 + pt) / 500)
                                ) * 500
for m in doi_ten + doi_gia_ten:
    k = i.get_loc(m)
    moi.loc[k, "Tên hàng"] = moi.loc[k, "Tên hàng"] + " (mẫu mới)"
for m in doi_dvt:
    k = i.get_loc(m)
    moi.loc[k, "ĐVT"] = {"Hộp": "Cây", "Cái": "Bộ", "Ram": "Xấp",
                         "Cuộn": "Lốc"}[moi.loc[k, "ĐVT"]]
ma_moi_doi = [f"VPP{s}" for s in rd.sample(
    sorted(set(range(1001, 9999)) - set(so_ma)), 2)]
hang_doi_ma = moi[moi["Mã hàng"].isin(doi_ma)].copy()
hang_doi_ma["Mã hàng"] = ma_moi_doi
moi = moi[~moi["Mã hàng"].isin(bo + doi_ma)]
moi = pd.concat([moi, pd.DataFrame(them_ds)[COT_CU], hang_doi_ma],
                ignore_index=True)

# ---- Khác biệt "giả": cùng nội dung nhưng ô lưu khác kiểu
moi = moi.astype({"Đơn giá": object})
khong_doi = moi.index[~moi["Mã hàng"].isin(
    doi_gia + doi_ten + doi_dvt + doi_gia_ten + ma_moi_doi
    + [h["Mã hàng"] for h in them_ds])]
chon = rd.sample(list(khong_doi), 60)
gia_chu, cach_thua, ma_thuong, to_hop = (chon[:30], chon[30:45], chon[45:52],
                                         chon[52:60])
for k in gia_chu:                                 # 45000 -> "45.000"
    moi.loc[k, "Đơn giá"] = f"{moi.loc[k, 'Đơn giá']:,}".replace(",", ".")
for k in cach_thua:                               # dấu cách thừa
    moi.loc[k, "Tên hàng"] = moi.loc[k, "Tên hàng"].replace(" ", "  ", 1) + " "
for k in ma_thuong:                               # " vpp1234"
    moi.loc[k, "Mã hàng"] = " " + moi.loc[k, "Mã hàng"].lower()
for k in to_hop:                                  # Unicode tổ hợp (NFD)
    moi.loc[k, "Tên hàng"] = unicodedata.normalize("NFD", moi.loc[k, "Tên hàng"])

# Nhà cung cấp sắp lại theo nhóm, theo tên; đổi thứ tự cột
moi = moi.sort_values(["Nhóm hàng", "Tên hàng"], key=lambda s: s.str.strip(),
                      ignore_index=True)
moi = moi[["Mã hàng", "Nhóm hàng", "Tên hàng", "ĐVT", "Đơn giá"]]

Path("du_lieu").mkdir(exist_ok=True)
cu.to_excel("du_lieu/bang_gia_T11.xlsx", index=False, sheet_name="Bảng giá")
moi.to_excel("du_lieu/bang_gia_T12.xlsx", index=False, sheet_name="Bảng giá")

# Vài dòng của bản mới, y như trong file, để xem trong video
la_chu = moi["Đơn giá"].map(lambda x: isinstance(x, str))
xem = sorted(set(moi.index[:2]) | set(moi.index[la_chu][:2])
             | set(moi.index[moi["Mã hàng"].str.startswith(" ")][:1]))

print("Đã tạo 2 file bảng giá giả lập (seed 2026):")
print(f"  du_lieu/bang_gia_T11.xlsx : {len(cu)} mã hàng (bản cũ)")
print(f"  du_lieu/bang_gia_T12.xlsx : {len(moi)} mã hàng (bản mới)")
print("Thay đổi THẬT cài vào bản mới:")
print(f"  Mã thêm mới                  : {N_THEM}")
print(f"  Mã bị bỏ                     : {len(bo)}")
print(f"  Hàng cũ đổi sang mã mới      : {len(doi_ma)}")
print(f"  Đổi giá / đổi tên / đổi ĐVT  : {len(doi_gia)} / {len(doi_ten)} / "
      f"{len(doi_dvt)}")
print(f"  Đổi cả giá lẫn tên           : {len(doi_gia_ten)}")
print("Khác biệt 'giả' (nội dung không đổi):")
print(f"  Giá lưu dạng chữ '45.000'    : {len(gia_chu)} ô")
print(f"  Tên có dấu cách thừa         : {len(cach_thua)} ô")
print(f"  Mã hàng viết thường, có cách : {len(ma_thuong)} ô")
print(f"  Tên gõ Unicode tổ hợp        : {len(to_hop)} ô")
print("  Thứ tự dòng: sắp theo nhóm, tên · thứ tự cột: đã đổi")
print("Vài dòng của bản mới, in dạng repr để thấy ô chữ và dấu cách:")
for i in xem:
    r = moi.loc[i]
    print(f"  dòng {i + 2:<4}{r['Mã hàng']!r:<11}{r['Tên hàng']!r:<33}"
          f"{r['Đơn giá']!r}")
