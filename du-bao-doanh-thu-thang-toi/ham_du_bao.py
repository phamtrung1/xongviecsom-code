"""Hàm dùng chung: đọc và kiểm tra dữ liệu, các cách dự báo, chạy lại quá khứ."""
import sys

import pandas as pd

import cau_hinh as ch
from tien_ich import so


def doc_file(duong_dan):
    df = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
    thieu = [c for c in (ch.COT_THANG, ch.COT_TIEN) if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: file thiếu cột {thieu}. Sửa cau_hinh.py")
    thang = pd.to_datetime(df[ch.COT_THANG], format=ch.DINH_DANG_THANG,
                           errors="coerce")
    if thang.isna().any():
        sys.exit(f"LỖI: {so(thang.isna().sum())} dòng có tháng sai định dạng")
    tien = df[ch.COT_TIEN].fillna("").str.strip()
    sai = tien[~tien.str.fullmatch(r"[0-9]+")]
    if len(sai):
        sys.exit(f"LỖI: {so(len(sai))}/{so(len(df))} ô doanh thu không phải "
                 f"số nguyên thuần, ví dụ '{sai.iloc[0]}'.\n"
                 "Xuất lại file, bỏ dấu phân cách hàng nghìn.")
    s = pd.Series(tien.astype("int64").to_numpy(), index=thang).sort_index()
    if s.index.duplicated().any():
        sys.exit("LỖI: có tháng xuất hiện hai lần")
    day_du = pd.date_range(s.index[0], s.index[-1], freq="MS")
    vang = day_du.difference(s.index)
    if len(vang):
        sys.exit(f"LỖI: thiếu {len(vang)} tháng, ví dụ {vang[0]:%m/%Y}.\n"
                 "Trung bình trượt tính theo hàng, thiếu tháng sẽ lấy nhầm "
                 "tháng.\nBổ sung tháng đó (kể cả khi doanh thu bằng 0).")
    if (s <= 0).any():
        sys.exit("LỖI: có tháng doanh thu bằng 0 hoặc âm, cần kiểm tra lại")
    return s


def tb_truot(k):
    return lambda lich_su: lich_su.tail(k).mean()


CACH = {
    "Bằng tháng trước": lambda lich_su: lich_su.iloc[-1],
    "TB trượt 3 tháng": tb_truot(3),
    "TB trượt 6 tháng": tb_truot(6),
    "TB trượt 12 tháng": tb_truot(12),
    "Cùng kỳ năm ngoái": lambda lich_su: lich_su.iloc[-12],
}
BAT_DAU = 12                         # cần ít nhất 12 tháng lịch sử


def chay_lai(s, cach):
    """Dự báo từng tháng, chỉ dùng dữ liệu TRƯỚC tháng đó."""
    ra = [cach(s.iloc[:i]) for i in range(BAT_DAU, len(s))]
    return pd.Series(ra, index=s.index[BAT_DAU:])


def do_sai_so(thuc, du_bao):
    sai = thuc.loc[du_bao.index] - du_bao
    return {"mae": sai.abs().mean(),
            "mape": (sai.abs() / thuc.loc[du_bao.index]).mean() * 100,
            "lech": sai.mean()}
