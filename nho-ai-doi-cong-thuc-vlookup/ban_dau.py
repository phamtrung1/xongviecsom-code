"""BẢN DỊCH ĐẦU TIÊN, kiểu code thường nhận được khi chỉ hỏi ngắn
"đổi VLOOKUP, SUMIF, COUNTIF sang pandas" (viết lại để minh họa)."""
import pandas as pd

from kiem_tra import FILE, cham_diem

don = pd.read_excel(FILE, sheet_name="Đơn hàng")
don = don.drop(columns=["Đơn giá", "Thành tiền"])    # bỏ cột Excel đã tính
gia = pd.read_excel(FILE, sheet_name="Bảng giá")
nv = pd.read_excel(FILE, sheet_name="Tổng hợp")[["Nhân viên"]]

# =VLOOKUP(D2,'Bảng giá'!A:C,3,FALSE)
don = don.merge(gia[["Mã hàng", "Đơn giá"]], on="Mã hàng", how="left")
# =E2*F2
don["Thành tiền"] = don["Số lượng"] * don["Đơn giá"]

# =COUNTIF('Đơn hàng'!C:C,A2)
nv["Số đơn"] = nv["Nhân viên"].map(don.groupby("Nhân viên").size())
# =SUMIF('Đơn hàng'!C:C,A2,'Đơn hàng'!G:G)
tong = don.groupby("Nhân viên")["Thành tiền"].sum()
nv["Doanh số"] = nv["Nhân viên"].map(tong)
# =COUNTIF('Đơn hàng'!G:G,">=5000000")
don_lon = (don["Thành tiền"] >= 5_000_000).sum()

lech = cham_diem("Bản đầu", don, nv, don_lon, "ket_qua_ban_dau.json")
print("Vài ô lệch tiêu biểu:")
vi_du = [next(x for x in lech if "+" in x[3]),          # dòng bị nhân bản
         next(x for x in lech if x[3] == "trống"),      # không tìm thấy mã
         next(x for x in lech if x[1] == "Số đơn"),
         *[x for x in lech if x[0] == "Hồ Thanh Tâm"], lech[-1]]
for ma, cot, excel, gia_tri in vi_du:
    print(f"  {ma} {cot}: Excel {excel}, pandas {gia_tri}")
