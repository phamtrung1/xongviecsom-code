"""5 phép kiểm tra cho code do AI viết + 1 tổng kiểm soát tính độc lập.
Mỗi phép thử MỘT hàm, với dữ liệu thật hoặc ví dụ tự tính tay.
Cách dùng: python kiem_tra.py code_ai   (thoát mã 1 nếu có lỗi)"""
import importlib
import sys

import pandas as pd

ten = sys.argv[1] if len(sys.argv) > 1 else "code_ai"
m = importlib.import_module(ten)
tho = pd.read_csv("don_hang_T11.csv", dtype=str)   # đọc mọi cột dạng chữ
nv = pd.read_csv("nhan_vien.csv", dtype=str)
DANH_MUC = ["Hà Nội", "Hải Phòng", "Đà Nẵng", "Cần Thơ"]
loi = []


def tien(x):
    return f"{x:,.0f}".replace(",", ".")


def ket_luan(so, dat, chi_tiet):
    print(f"    {'ĐẠT' if dat else 'LỖI'}  {chi_tiet}")
    if not dat:
        loi.append(so)


def thu(ham, *doi_so):                  # hàm báo lỗi rõ ràng cũng là ĐẠT
    try:
        return ham(*doi_so), None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


# Đáp án "thô" để đối chiếu: chỉ dùng thao tác chuỗi đơn giản
dung_tien = tho["Số tiền"].str.replace(".", "", regex=False).astype("int64")
la_t11 = tho["Ngày"].str.endswith("/11/2026")
print(f"KIỂM TRA {ten}.py với don_hang_T11.csv ({len(tho)} dòng)")

print("[1] Số tiền: đổi sang số có làm mất hay làm méo ô nào?")
so = m.doc_so_tien(tho["Số tiền"])
rong = tho["Số tiền"][so.isna()]
meo = tho["Số tiền"][so.notna() & (so != dung_tien)]
ket_luan(1, len(rong) == 0, f"{len(rong)} ô thành rỗng"
         + (f", ví dụ {rong.iloc[0]!r}" if len(rong) else ""))
ket_luan(1, len(meo) == 0, f"{len(meo)} ô sai giá trị"
         + (f", ví dụ {meo.iloc[0]!r} → {so[meo.index[0]]:g}" if len(meo) else ""))

print("[2] Ngày: số đơn tháng 11 có khớp với đếm thẳng từ chuỗi gốc?")
ngay = m.doc_ngay(tho["Ngày"])
code_t11 = (ngay.dt.month == 11) & (ngay.dt.year == 2026)
lech = tho["Ngày"][code_t11 != la_t11]
ket_luan(2, len(lech) == 0, f"đếm chuỗi '../11/2026': {la_t11.sum()} đơn, "
         f"code đọc ra: {code_t11.sum()} đơn")
if len(lech):
    i = lech.index[0]
    print(f"          ví dụ {tho['Ngày'][i]!r} → {ngay[i]:%d/%m/%Y}")

print("[3] Chi nhánh: còn giá trị nào ngoài danh mục 4 chi nhánh?")
cn, bao_loi = thu(m.chuan_chi_nhanh, tho["Chi nhánh"])
if bao_loi:
    ket_luan(3, True, f"hàm dừng và báo: {bao_loi[:50]}")
else:
    la = cn[~cn.isin(DANH_MUC)].value_counts()
    ket_luan(3, la.empty, (f"{len(la)} giá trị lạ: " + ", ".join(
        f"{k!r} {v} dòng" for k, v in la.items())) if len(la) else
        f"{cn.nunique()} giá trị, đều nằm trong danh mục")

print("[4] Ngưỡng thưởng: thử 3 ca biên đã tính tay")
for x, mong in [(149_990_000, False), (150_000_000, True), (150_010_000, True)]:
    ra = bool(m.du_thuong(x))
    ket_luan(4, ra == mong, f"{tien(x)} → {'có' if ra else 'không'} thưởng"
             f" (đúng phải là: {'có' if mong else 'không'})")

print("[5] Ghép tên nhân viên: số dòng trước và sau có bằng nhau?")
don = tho[["Mã đơn", "Mã NV"]]
sau, bao_loi = thu(m.ghep_ten, don, nv)
trung = sorted(nv.loc[nv["Mã NV"].duplicated(), "Mã NV"])
if bao_loi:
    ket_luan(5, True, f"hàm dừng và báo: {bao_loi[:50]}")
else:
    ket_luan(5, len(sau) == len(don), f"trước {len(don)} dòng, sau {len(sau)}"
             f" dòng (mã trùng trong danh sách NV: {', '.join(trung)})")

print("TỔNG KIỂM SOÁT tháng 11 (tính độc lập, cách thô nhất):")
kiem_soat = dung_tien[la_t11].sum()
theo_cn = m.bao_cao()[0]
print(f"    Đáp án thô: {tien(kiem_soat):>15} đồng")
print(f"    Code ra:    {tien(theo_cn.sum()):>15} đồng, "
      f"lệch {tien(theo_cn.sum() - kiem_soat)}")
if theo_cn.sum() != kiem_soat:
    loi.append(0)
so_dat = 5 - len({x for x in loi if x})
print(f"KẾT QUẢ: {so_dat}/5 phép kiểm tra đạt, tổng kiểm soát "
      f"{'KHỚP' if 0 not in loi else 'LỆCH'}")
sys.exit(1 if loi else 0)
