"""Đọc file đơn hàng (.csv hoặc .xlsx) và tìm ô thiếu theo quy_dinh.py."""
import sys
import textwrap

import pandas as pd

import quy_dinh as qd


def so(x):                       # in số kiểu Việt Nam: 1234567 -> 1.234.567
    return f"{x:,}".replace(",", ".")


def doc_file(duong_dan):
    # Đọc MỌI ô dưới dạng chữ và tắt danh sách "NA" mặc định của pandas
    if duong_dan.endswith(".xlsx"):
        df = pd.read_excel(duong_dan, dtype=str, keep_default_na=False)
    else:
        df = pd.read_csv(duong_dan, dtype=str, keep_default_na=False,
                         encoding="utf-8-sig")
    thieu = [c for c in qd.COT if c not in df.columns]
    if thieu:
        co = textwrap.fill(", ".join(df.columns), 74, initial_indent="  ",
                           subsequent_indent="  ")
        sys.exit(f"LỖI: file thiếu cột {', '.join(thieu)}.\n"
                 f"Các cột có trong file:\n{co}\n"
                 "Đổi tên cột trong file, hoặc sửa mục COT\n"
                 "trong quy_dinh.py.")
    return df[qd.COT]


def o_thieu(df):
    """Bảng đúng/sai cùng kích thước với df: True là ô được coi là chưa có."""
    sach = df.apply(lambda cot: cot.str.strip().str.lower())
    return sach.isin(qd.TOKEN_THIEU)


def o_khong_phai_so(df, thieu):
    """Ô có chữ nhưng không phải số nguyên không âm (ví dụ '150k')."""
    ket_qua = pd.DataFrame(False, index=df.index, columns=qd.BAT_BUOC)
    for cot in qd.COT_SO:
        la_so = df[cot].str.strip().str.fullmatch(r"\d+")
        ket_qua[cot] = ~la_so & ~thieu[cot]
    return ket_qua
