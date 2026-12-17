"""BẢN NHÁP ĐẦU TIÊN (giả lập do kênh tự viết, tái hiện kiểu lỗi hay gặp
khi nhờ AI viết code làm sạch; không phải đầu ra của một công cụ AI cụ thể).
Chạy êm, không báo lỗi. Hãy để file kiem_tra.py tìm ra chỗ sai."""
import re

import pandas as pd

from quy_tac import MAU_EMAIL, MAU_MST, TEN_GOI_KHAC


def chuan_chu(x):
    return " ".join(str(x).split())


def chuan_ten(x):
    x = re.sub(r"^(cty|công ty)\b", "Công ty", chuan_chu(x), flags=re.I)
    return re.sub(r"^Công ty CP\b", "Công ty Cổ phần", x)


def chuan_mst(x):
    x = re.sub(r"[ .]", "", chuan_chu(x))
    if re.fullmatch(r"\d{13}", x):
        x = x[:10] + "-" + x[10:]
    return x if re.match(MAU_MST, x) else None


def chuan_email(x):
    x = chuan_chu(x).lower()
    return x if re.fullmatch(MAU_EMAIL, x) else None


def chuan_tinh(x):
    them = {"đn": "Đà Nẵng"}
    k = chuan_chu(x).casefold()
    return TEN_GOI_KHAC.get(k, them.get(k, chuan_chu(x)))


HAM = {"Tên đơn vị": chuan_ten, "MST": chuan_mst,
       "Email nhận HĐ": chuan_email, "Tỉnh/TP": chuan_tinh}


def lam_sach(tho: pd.DataFrame):
    df = tho.copy()
    loi = {}
    for cot, ham in HAM.items():
        moi = df[cot].map(ham)
        for i in moi.index[moi.isna()]:
            loi.setdefault(i, []).append(f"{cot} không hợp lệ")
        df[cot] = moi.fillna(df[cot])
    can_xem = df.loc[sorted(loi)].copy()
    can_xem["Lý do"] = ["; ".join(loi[i]) for i in can_xem.index]
    tot = df.drop(index=list(loi))
    bo = tot[tot.duplicated(subset=["MST"])]
    sach = tot.drop_duplicates(subset=["MST"])
    return sach, bo, can_xem, pd.DataFrame()
