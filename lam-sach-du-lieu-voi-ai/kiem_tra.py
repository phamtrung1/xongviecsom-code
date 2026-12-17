"""Kiểm lại kết quả làm sạch: 4 phép kiểm tra không phụ thuộc vào cách code
được viết, rồi lấy mẫu ô đã sửa để người kiểm bằng mắt.
Cách dùng: python kiem_tra.py lam_sach_nhap   (thoát mã 1 nếu có lỗi)"""
import importlib
import sys

import pandas as pd

from quy_tac import COT_SO_SANH, DANH_MUC_TINH, MAU_EMAIL, MAU_MST, VI_DU

ten = sys.argv[1] if len(sys.argv) > 1 else "lam_sach"
m = importlib.import_module(ten)
tho = pd.read_csv("khach_hang_tho.csv", dtype=str, keep_default_na=False)
sach, bo, can_xem, _ = m.lam_sach(tho)
loi = set()


def ket_luan(so, dat, chi_tiet):
    print(f"    {'ĐẠT' if dat else 'LỖI'}  {chi_tiet}")
    if not dat:
        loi.add(so)


print(f"KIỂM TRA {ten}.py với khach_hang_tho.csv ({len(tho)} dòng)")

print("[1] Ví dụ viết tay trong quy_tac.py: code có ra đúng như mong muốn?")
sai = [(qt, vao, ra, mong) for qt, ham, vao, mong in VI_DU
       if (ra := getattr(m, ham)(vao)) != mong]
ket_luan(1, not sai, f"{len(VI_DU) - len(sai)}/{len(VI_DU)} ví dụ đúng")
for qt, vao, ra, mong in sai:
    print(f"          {qt} {vao!r} → {ra!r}, mong: {mong!r}")

print("[2] Đủ dòng: sạch + bỏ vì trùng + cần xem = đầu vào?")
ra_dong = pd.concat([sach["Dòng"], bo["Dòng"], can_xem["Dòng"]])
du = sorted(ra_dong, key=int) == sorted(tho["Dòng"], key=int)
ket_luan(2, du, f"{len(sach)} + {len(bo)} + {len(can_xem)} = {len(ra_dong)}"
         f", đầu vào {len(tho)}")

print("[3] Mỗi dòng bị bỏ có giống hệt một dòng còn giữ?")
giu = set(map(tuple, sach[COT_SO_SANH].values))
khac = bo[[tuple(r) not in giu for r in bo[COT_SO_SANH].values]]
ket_luan(3, khac.empty, f"{len(bo) - len(khac)}/{len(bo)} dòng bỏ là trùng thật")
if len(khac):
    r = khac.iloc[0]
    g = sach[sach["MST"] == r["MST"]].iloc[0]
    print(f"          ví dụ dòng {r['Dòng']}: {r['Email nhận HĐ']}")
    print(f"          bị bỏ, dòng {g['Dòng']} giữ lại: {g['Email nhận HĐ']}")

print("[4] Bảng sạch: mọi ô đúng định dạng, đúng danh mục?")
for cot, ok in [("MST", sach["MST"].str.fullmatch(MAU_MST)),
                ("Email nhận HĐ", sach["Email nhận HĐ"].str.fullmatch(MAU_EMAIL)),
                ("Tỉnh/TP", sach["Tỉnh/TP"].isin(DANH_MUC_TINH))]:
    xau = sach.loc[~ok, cot]
    ket_luan(4, xau.empty, f"{cot}: {len(xau)} ô sai" + (
        f", ví dụ {xau.iloc[0]!r}" if len(xau) else ""))
trung_mst = sach["MST"].duplicated().sum()
ket_luan(4, trung_mst == 0, f"MST lặp lại trong bảng sạch: {trung_mst}")
print(f"KẾT QUẢ: {4 - len(loi)}/4 phép kiểm tra đạt")

print("Thống kê: số ô khác với file thô, theo cột (bảng sạch)")
goc = tho.set_index("Dòng").loc[sach["Dòng"]]
for cot in COT_SO_SANH + ["Người nhập"]:
    n = (goc[cot].values != sach[cot].values).sum()
    print(f"    {cot:<16}{n:>5} ô")

print("Mẫu 4 ô đã sửa để kiểm bằng mắt (chọn ngẫu nhiên, seed 1):")
doi = [(d, c, goc.at[d, c], v)
       for d, hang in zip(sach["Dòng"], sach[COT_SO_SANH].values)
       for c, v in zip(COT_SO_SANH, hang) if goc.at[d, c] != v]
mau = pd.DataFrame(doi, columns=["Dòng", "Cột", "Cũ", "Mới"]).sample(4, random_state=1)
mau.to_csv(f"{ten}_mau_kiem_tay.csv", index=False)
for r in mau.itertuples(index=False):
    print(f"    dòng {r[0]}, cột {r[1]}:  {r[2]!r}")
    print(f"      → {r[3]!r}")

sys.exit(1 if loi else 0)
