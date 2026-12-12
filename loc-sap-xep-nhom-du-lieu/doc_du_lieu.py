"""Đọc sổ đề nghị thanh toán và sửa lỗi nhập liệu ở cột Phòng ban.
Các script lọc, sắp xếp, nhóm đều gọi hàm doc_bang() trong file này."""
import pandas as pd

FILE = "du_lieu/de_nghi_thanh_toan_Q3_2026.xlsx"


def doc_bang(file=FILE):
    df = pd.read_excel(file)
    df["Phòng ban"] = (df["Phòng ban"]
                       .str.strip()          # bỏ dấu cách thừa hai đầu
                       .str.capitalize())    # "kinh doanh" -> "Kinh doanh"
    return df


def so(x):
    """1250000 -> '1.250.000' (dấu chấm ngăn cách hàng nghìn)."""
    return f"{int(x):,}".replace(",", ".")
