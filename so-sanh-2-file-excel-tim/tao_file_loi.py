"""Giả lập tình huống hay gặp: nhà cung cấp gửi lại bảng giá T12, trong đó
có người dán thêm dòng nên một mã hàng xuất hiện 2 lần với 2 mức giá."""
import pandas as pd

df = pd.read_excel("du_lieu/bang_gia_T12.xlsx")
a = df.iloc[[40]].copy()                        # dán lại, sửa giá tay
a["Đơn giá"] = int(df.iloc[40]["Đơn giá"]) + 5000
b = df.iloc[[120]].copy()                       # dán trùng y hệt
df = pd.concat([df.iloc[:60], a, df.iloc[60:150], b, df.iloc[150:]],
               ignore_index=True)
df.to_excel("du_lieu/bang_gia_T12_gui_lai.xlsx", index=False,
            sheet_name="Bảng giá")
print(f"Đã tạo du_lieu/bang_gia_T12_gui_lai.xlsx: {len(df)} dòng")
dep = lambda v: f"{int(v):,}".replace(",", ".")
print(f"  {a.iloc[0]['Mã hàng']} có thêm 1 dòng, giá khác: "
      f"{dep(df.iloc[40]['Đơn giá'])} và {dep(a.iloc[0]['Đơn giá'])}")
print(f"  {b.iloc[0]['Mã hàng']} có thêm 1 dòng giống hệt")
