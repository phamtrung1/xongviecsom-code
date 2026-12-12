"""Những lỗi hay gặp khi chuyển từ Excel sang pandas, chạy thật từng lỗi."""
import pandas as pd

from doc_du_lieu import FILE, doc_bang, so

df = doc_bang()


def thu(ten, ham):
    try:
        kq = ham()
        print(f"{ten}: OK, {len(kq)} dòng")
    except Exception as loi:
        print(f"{ten}: {type(loi).__name__}")
        print(f"  {str(loi).split('. ')[0][:76]}")   # câu đầu của thông báo


# Lỗi 1: dùng chữ and / or như khi nói, thay vì & và |
thu("Lỗi 1, dùng and", lambda: df[(df["Phòng ban"] == "Kinh doanh")
                                   and (df["Số tiền"] > 5_000_000)])
# Lỗi 2: quên ngoặc đơn quanh từng điều kiện
thu("Lỗi 2, thiếu ngoặc", lambda: df[df["Số tiền"] > 5_000_000
                                      & df["Loại chi phí"] == "Tiếp khách"])
thu("Đúng: & và có ngoặc", lambda: df[(df["Số tiền"] > 5_000_000)
                                       & (df["Loại chi phí"] == "Tiếp khách")])

# Lỗi 3: lọc trên dữ liệu chưa làm sạch, sót dòng mà không báo gì
tho = pd.read_excel(FILE)
n_tho = (tho["Phòng ban"] == "Kinh doanh").sum()
n_sach = (df["Phòng ban"] == "Kinh doanh").sum()
print(f"Lỗi 3, chưa làm sạch: lọc Kinh doanh được {n_tho} dòng, "
      f"làm sạch rồi được {n_sach}")

# Lỗi 4: số tiền bị đọc thành chữ, sắp xếp theo kiểu chữ cái
csv = pd.read_csv("du_lieu/de_nghi_xuat_phan_mem.csv")
print(f"Lỗi 4, đọc CSV mặc định: cột Số tiền có kiểu {csv['Số tiền'].dtype}")
sai = csv.sort_values("Số tiền", ascending=False)["Số tiền"].head(3)
print("  3 số 'lớn nhất' khi là chữ: " + ", ".join(sai))
csv = pd.read_csv("du_lieu/de_nghi_xuat_phan_mem.csv", thousands=".")
dung = csv.sort_values("Số tiền", ascending=False)["Số tiền"].head(3)
print(f"  Thêm thousands='.': cột Số tiền có kiểu {csv['Số tiền'].dtype}")
print("  3 số lớn nhất khi là số: " + ", ".join(map(so, dung)))
