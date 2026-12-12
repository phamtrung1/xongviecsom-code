"""Thao tác 1-4: đọc file, chọn sheet, bỏ dòng thừa, đọc nhiều sheet."""
import pandas as pd

FILE = "du_lieu/xuat_kho_Q3_2026.xlsx"
XEM = ["Ngày", "Số phiếu", "Phòng ban", "Mặt hàng", "SL"]

# [1] Đọc thẳng: lấy sheet đầu tiên, coi dòng 1 là tên cột
df = pd.read_excel(FILE)
print(f"[1] Đọc thẳng: {df.shape[0]} dòng x {df.shape[1]} cột")
print("    Tên cột:", " | ".join(str(c) for c in df.columns[:3]), "| ...")

# [2] Xem file có những sheet nào, rồi chọn đúng sheet cần đọc
ten_sheet = pd.ExcelFile(FILE).sheet_names
print("[2] Các sheet:", ten_sheet)
t8 = pd.read_excel(FILE, sheet_name="Tháng 8")
print(f"    Sheet 'Tháng 8': {t8.shape[0]} dòng x {t8.shape[1]} cột")

# [3] Dòng 4 mới là tên cột (header=3, đếm từ 0); bỏ dòng Tổng cộng ở cuối
t7 = pd.read_excel(FILE, sheet_name="Tháng 7", header=3, skipfooter=1)
print(f"[3] header=3, skipfooter=1: {t7.shape[0]} dòng x {t7.shape[1]} cột")
print("    Tên cột:", ", ".join(t7.columns[:6]))
print("            ", ", ".join(t7.columns[6:]))
print(t7[XEM].head(3).to_string(index=False))
print("    Dòng cuối:", t7["Mặt hàng"].iloc[-1], "(không còn Tổng cộng)")

# [4] sheet_name=None đọc MỌI sheet, kể cả sheet Ghi chú không cùng mẫu
try:
    pd.read_excel(FILE, sheet_name=None, header=3, skipfooter=1)
except ValueError as loi:
    print("[4] sheet_name=None -> ValueError:",
          str(loi)[str(loi).find("only"):])
cac_thang = [t for t in ten_sheet if t.startswith("Tháng")]
tat_ca = pd.read_excel(FILE, sheet_name=cac_thang, header=3, skipfooter=1)
print(f"    Lọc tên sheet trước, kết quả là {type(tat_ca).__name__}:")
print("     ", ", ".join(f"{k}: {len(v)} dòng" for k, v in tat_ca.items()))
quy3 = pd.concat(tat_ca, names=["Sheet", "Dòng"]).reset_index(level=0)
print(f"    Nối lại: {len(quy3)} dòng x {quy3.shape[1]} cột"
      " (thêm cột Sheet)")
