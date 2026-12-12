"""Cách làm cũ: dán đi dán lại cùng một đoạn xử lý cho từng file.
Bản thứ ba cố ý bị lệch một chút, giống chuyện hay xảy ra khi sao chép."""
import pandas as pd

# --- File 1: doanh thu ---
a = pd.read_csv("du_lieu/doanh_thu.csv", dtype=str)
a["tien"] = a["Doanh thu"].str.replace(" đ", "", regex=False)
a["tien"] = a["tien"].str.replace(".", "", regex=False)
a["tien"] = pd.to_numeric(a["tien"], errors="coerce")
print("doanh_thu.csv: tổng", f"{int(a['tien'].sum()):,}".replace(",", "."),
      "| bỏ qua", int(a["tien"].isna().sum()), "dòng")

# --- File 2: chi phí ---
b = pd.read_csv("du_lieu/chi_phi.csv", dtype=str)
b["tien"] = b["Số tiền"].str.replace(" đ", "", regex=False)
b["tien"] = b["tien"].str.replace(".", "", regex=False)
b["tien"] = pd.to_numeric(b["tien"], errors="coerce")
print("chi_phi.csv:   tổng", f"{int(b['tien'].sum()):,}".replace(",", "."),
      "| bỏ qua", int(b["tien"].isna().sum()), "dòng")

# --- File 3: nhập kho (bản dán lại, quên đổi " đ" thành " VNĐ") ---
c = pd.read_csv("du_lieu/nhap_kho.csv", dtype=str)
c["tien"] = c["Thành tiền"].str.replace(" đ", "", regex=False)
c["tien"] = c["tien"].str.replace(".", "", regex=False)
c["tien"] = pd.to_numeric(c["tien"], errors="coerce")
print("nhap_kho.csv:  tổng", f"{int(c['tien'].sum()):,}".replace(",", "."),
      "| bỏ qua", int(c["tien"].isna().sum()), "dòng")
