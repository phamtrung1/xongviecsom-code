"""Làm sạch danh sách khách hàng theo quy_tac.py (bản đã kiểm lại).
Trả về 4 bảng: sạch, bỏ vì trùng, cần xem (kèm lý do), nhật ký thay đổi."""
import re

import pandas as pd

from quy_tac import COT_SO_SANH, MAU_EMAIL, MAU_MST, TEN_GOI_KHAC


def chuan_chu(x):                                   # R1
    return " ".join(str(x).split())


def chuan_ten(x):                                   # R2
    x = re.sub(r"^(cty|công ty)\b", "Công ty", chuan_chu(x), flags=re.I)
    return re.sub(r"^Công ty CP\b", "Công ty Cổ phần", x)


def chuan_mst(x):                                   # R3
    x = re.sub(r"[ .]", "", chuan_chu(x))
    if re.fullmatch(r"\d{13}", x):
        x = x[:10] + "-" + x[10:]
    return x if re.fullmatch(MAU_MST, x) else None


def chuan_email(x):                                 # R4
    x = chuan_chu(x).lower()
    return x if re.fullmatch(MAU_EMAIL, x) else None


def chuan_tinh(x):                                  # R5
    return TEN_GOI_KHAC.get(chuan_chu(x).casefold())


HAM = {"Tên đơn vị": chuan_ten, "MST": chuan_mst,
       "Email nhận HĐ": chuan_email, "Tỉnh/TP": chuan_tinh}
QT = {"Tên đơn vị": "R2", "MST": "R3", "Email nhận HĐ": "R4", "Tỉnh/TP": "R5"}


def lam_sach(tho: pd.DataFrame):
    df = tho.copy()
    ly_do, nhat_ky = {}, []
    for cot, ham in HAM.items():
        for i, cu in tho[cot].items():
            moi = ham(cu)
            if moi is None:                         # không tự sửa: ghi lý do
                ly_do.setdefault(i, []).append(f"{cot} không hợp lệ")
                df.at[i, cot] = chuan_chu(cu)
            elif moi != cu:
                qt = "R1" if moi == chuan_chu(cu) else QT[cot]
                nhat_ky.append([tho.at[i, "Dòng"], cot, cu, moi, qt])
                df.at[i, cot] = moi
    tot = df.drop(index=list(ly_do))
    trung = tot.duplicated(subset=COT_SO_SANH, keep="first")   # R6
    bo = tot[trung]
    tot = tot[~trung]
    cung_mst = tot["MST"].duplicated(keep=False)                # R6
    for i in tot.index[cung_mst]:
        ly_do.setdefault(i, []).append("Cùng MST, khác thông tin")
    can_xem = df.loc[sorted(ly_do)].copy()
    can_xem["Lý do"] = ["; ".join(ly_do[i]) for i in can_xem.index]
    sach = tot[~cung_mst]
    nk = pd.DataFrame(nhat_ky, columns=["Dòng", "Cột", "Cũ", "Mới", "Quy tắc"])
    return sach, bo, can_xem, nk
