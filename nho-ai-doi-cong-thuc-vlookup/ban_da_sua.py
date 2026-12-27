"""BẢN ĐÃ SỬA: giữ đúng 3 quy tắc của Excel mà bản đầu bỏ sót."""
import pandas as pd

from kiem_tra import FILE, cham_diem, so

don = pd.read_excel(FILE, sheet_name="Đơn hàng")
don = don.drop(columns=["Đơn giá", "Thành tiền"])
gia = pd.read_excel(FILE, sheet_name="Bảng giá")
nv = pd.read_excel(FILE, sheet_name="Tổng hợp")[["Nhân viên"]]
khoa = lambda c: c.astype(str).str.upper()  # không phân biệt hoa thường

# Quy tắc 1: VLOOKUP lấy dòng ĐẦU TIÊN khớp -> báo mã lặp, giữ dòng đầu
gia["khóa"] = khoa(gia["Mã hàng"])
lap = gia[gia["khóa"].duplicated(keep=False)]
for i, r in lap.iterrows():
    print(f"Mã lặp: dòng {i + 2}, {r['Mã hàng']}, giá {so(r['Đơn giá'])}")
bang_gia = gia.drop_duplicates("khóa").set_index("khóa")["Đơn giá"]

# Quy tắc 2: không phân biệt hoa thường; map giữ nguyên số dòng
don["Đơn giá"] = khoa(don["Mã hàng"]).map(bang_gia)
thieu = don[don["Đơn giá"].isna()]
print(f"Mã không tìm thấy (Excel sẽ báo lỗi): {len(thieu)} dòng")
don["Thành tiền"] = don["Số lượng"] * don["Đơn giá"]

# Quy tắc 3: COUNTIF, SUMIF trả về 0 khi không có dòng nào khớp
ten_nv = khoa(don["Nhân viên"])
nv["Số đơn"] = khoa(nv["Nhân viên"]).map(ten_nv.value_counts()).fillna(0)
tong = don.groupby(ten_nv)["Thành tiền"].sum()
nv["Doanh số"] = khoa(nv["Nhân viên"]).map(tong).fillna(0)
don_lon = int((don["Thành tiền"] >= 5_000_000).sum())

cham_diem("Bản đã sửa", don, nv, don_lon, "ket_qua_ban_da_sua.json")
sp09 = don[khoa(don["Mã hàng"]) == "SP09"]
chenh = sp09["Số lượng"].sum() * lap["Đơn giá"].diff().iloc[-1]
print(f"Nếu SP09 lấy giá dòng sau: {len(sp09)} đơn, +{so(chenh)} đồng")
don.to_csv("don_hang_pandas.csv", index=False)
