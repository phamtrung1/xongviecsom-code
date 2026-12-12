"""Bước 2: LỌC dữ liệu. Mỗi phép lọc của Excel là một điều kiện
đúng/sai trên từng dòng; pandas giữ lại những dòng có giá trị đúng."""
from doc_du_lieu import doc_bang, so

df = doc_bang()


def bao(ten, kq):
    print(f"{ten:<40}{len(kq):>4} phiếu{so(kq['Số tiền'].sum()):>15} đ")


bao("Cả bảng", df)
# 1) Chọn một giá trị trong nút lọc
kd = df[df["Phòng ban"] == "Kinh doanh"]
bao("1. Phòng ban = Kinh doanh", kd)
# 2) Tích nhiều giá trị trong cùng một cột
chua_xong = df[df["Trạng thái"].isin(["Chờ duyệt", "Từ chối"])]
bao("2. Trạng thái: Chờ duyệt hoặc Từ chối", chua_xong)
# 3) Lọc số: lớn hơn, nằm trong khoảng
bao("3. Số tiền > 5.000.000", df[df["Số tiền"] > 5_000_000])
bao("4. Từ 1 đến 2 triệu",
    df[df["Số tiền"].between(1_000_000, 2_000_000)])
# 4) Lọc chữ: diễn giải có chứa "máy in" (không phân biệt hoa thường)
may_in = df[df["Diễn giải"].str.contains("máy in", case=False)]
bao("5. Diễn giải chứa 'máy in'", may_in)
# 5) Lọc ngày: cả tháng 8
bao("6. Ngày trong tháng 8", df[df["Ngày"].dt.month == 8])
# 6) Nhiều cột cùng lúc: VÀ dùng &, mỗi điều kiện trong ngoặc đơn
lon = df[(df["Phòng ban"] == "Kinh doanh")
         & (df["Loại chi phí"] == "Tiếp khách")
         & (df["Số tiền"] > 5_000_000)]
bao("7. Kinh doanh VÀ Tiếp khách VÀ > 5 triệu", lon)
# 7) HOẶC giữa hai cột khác nhau dùng |
bao("8. Tiếp khách HOẶC > 5 triệu",
    df[(df["Loại chi phí"] == "Tiếp khách") | (df["Số tiền"] > 5_000_000)])

# Kết quả phép lọc 7, xuất ra CSV cho bảng minh họa
xem = lon[["Số phiếu", "Ngày", "Nhân viên", "Diễn giải", "Số tiền"]].copy()
xem["Ngày"] = xem["Ngày"].dt.strftime("%d/%m/%Y")
xem["Số tiền"] = xem["Số tiền"].map(so)
xem.to_csv("loc_ket_qua.csv", index=False)
print(f"Đã lưu {len(xem)} dòng của phép lọc 7 vào loc_ket_qua.csv")
