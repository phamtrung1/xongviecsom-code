"""Tính số liệu tuần từ file nhật ký đơn hàng: đọc, làm sạch, chọn tuần,
so với tuần trước, và tự rút ra vài điểm cần chú ý."""
import sys
from datetime import date, timedelta

import pandas as pd

import cau_hinh as ch

THU = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
TEN_THU = ["thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy",
           "Chủ nhật"]


def so_vn(n):                      # 1234567 -> "1.234.567"
    return f"{round(n):,}".replace(",", ".")


def pt(x, le=1):                   # 0.1234 -> "12,3%"
    return f"{x * 100:.{le}f}".replace(".", ",") + "%"


def trieu(n):                      # 412580000 -> "412,6"
    return f"{n / 1e6:.1f}".replace(".", ",")


def doc_du_lieu(file=ch.FILE):
    df = pd.read_excel(file, sheet_name=ch.SHEET)
    thieu = [c for c in ch.COT if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: file thiếu cột {thieu}. Cột đang có: {list(df.columns)}")
    df = df.rename(columns=ch.COT)[list(ch.COT.values())]
    so_dong = len(df)
    tho = df[["ngay", "tien"]].assign(ngay=pd.to_datetime(df["ngay"]))
    df = df.drop_duplicates("ma")                      # nhập trùng mã đơn
    df["ngay"] = pd.to_datetime(df["ngay"]).dt.normalize()
    df["huy"] = df["tt"].astype(str).str.strip().str.lower().str.contains(
        ch.TU_HUY)
    return df, {"so_dong": so_dong, "trung": so_dong - len(df), "tho": tho}


def chon_tuan(df, ma_tuan=None):
    """Trả về ngày thứ Hai của tuần cần báo cáo. Mặc định: tuần đủ 7 ngày
    gần nhất. Tuần chưa có đủ dữ liệu thì dừng, không vẽ nửa tuần."""
    cuoi = df["ngay"].max().date()
    if ma_tuan is None:
        cn = cuoi - timedelta(days=cuoi.isoweekday() % 7)   # CN gần nhất
        return cn - timedelta(days=6)
    nam, tuan = ma_tuan.split("-W")
    t2 = date.fromisocalendar(int(nam), int(tuan), 1)
    if cuoi < t2 + timedelta(days=6):
        co = (cuoi - t2).days + 1
        sys.exit(f"DỪNG: tuần {tuan} ({t2:%d/%m}–{t2 + timedelta(6):%d/%m}) "
                 f"mới có dữ liệu {max(co, 0)}/7 ngày, đến {cuoi:%d/%m}.\n"
                 "So nửa tuần với cả tuần trước sẽ ra số giảm giả.\n"
                 "Hãy chạy lại sau Chủ nhật, hoặc bỏ trống để lấy tuần đủ "
                 "gần nhất.")
    return t2


def mot_tuan(df, t2):
    t2 = pd.Timestamp(t2)
    w = df[(df["ngay"] >= t2) & (df["ngay"] < t2 + pd.Timedelta(days=7))]
    xong = w[~w["huy"]]
    ngay = xong.groupby("ngay")["tien"].sum()
    nv = (xong.groupby("nv").agg(don=("ma", "size"), tien=("tien", "sum"))
          .reindex(sorted(df["nv"].unique()), fill_value=0).astype(int)
          .sort_values("tien", ascending=False))
    nv["dat"] = nv["tien"] / ch.CHI_TIEU_NV
    return {"t2": t2.date(), "tien": int(xong["tien"].sum()),
            "don": len(xong), "huy": int(w["huy"].sum()), "tong": len(w),
            "tb": xong["tien"].sum() / max(len(xong), 1),
            "ty_le_huy": w["huy"].mean() if len(w) else 0.0,
            "ngay": [int(ngay.get(t2 + pd.Timedelta(days=i), 0))
                     for i in range(7)],
            "nv": nv}


def chu_y(nay, truoc):
    """Tối đa 3 câu ngắn, mỗi câu dựa trên một quy tắc cố định."""
    ds = []
    giam = [(b / a - 1, i) for i, (a, b) in
            enumerate(zip(truoc["ngay"], nay["ngay"])) if a > 0]
    muc, i = min(giam)
    if muc <= -ch.NGUONG_NGAY:
        d = nay["t2"] + timedelta(days=i)
        ds.append(f"{TEN_THU[i][0].upper() + TEN_THU[i][1:]} {d:%d/%m}: "
                  f"{trieu(nay['ngay'][i])} triệu, giảm {pt(-muc, 0)} so với "
                  "cùng thứ tuần trước")
    thap = nay["nv"][nay["nv"]["dat"] < ch.NGUONG_CANH_BAO].sort_values("dat")
    if len(thap):
        ds.append(f"Dưới {pt(ch.NGUONG_CANH_BAO, 0)} chỉ tiêu: " + ", ".join(
            f"{ten} {pt(r['dat'], 0)}" for ten, r in thap.iterrows()))
    tang = nay["ty_le_huy"] - truoc["ty_le_huy"]
    if tang >= ch.NGUONG_HUY:
        ds.append(f"Tỷ lệ hủy {pt(nay['ty_le_huy'])}, tăng "
                  f"{f'{tang * 100:.1f}'.replace('.', ',')} điểm % so với "
                  "tuần trước")
    return ds[:3]


def tong_hop(ma_tuan=None):
    df, tk = doc_du_lieu()
    t2 = chon_tuan(df, ma_tuan)
    nay, truoc = mot_tuan(df, t2), mot_tuan(df, t2 - timedelta(days=7))
    tho = tk.pop("tho")                 # cộng thẳng: chưa bỏ trùng, chưa bỏ hủy
    a = pd.Timestamp(t2)
    cong_thang = tho[(tho["ngay"] >= a) & (tho["ngay"] < a + pd.Timedelta(
        days=7))]["tien"].sum()
    return {"nay": nay, "truoc": truoc, "chu_y": chu_y(nay, truoc),
            "cuoi": df["ngay"].max().date(), "cong_thang": int(cong_thang),
            **tk}


def doi(a, b):                      # % thay đổi so với tuần trước
    return a / b - 1 if b else 0.0


if __name__ == "__main__":
    s = tong_hop(sys.argv[1] if len(sys.argv) > 1 else None)
    nay, truoc = s["nay"], s["truoc"]
    t2 = nay["t2"]
    print(f"Đọc {s['so_dong']} dòng, bỏ {s['trung']} dòng trùng mã đơn")
    print(f"Tuần {t2.isocalendar().week}: {t2:%d/%m}–"
          f"{t2 + timedelta(6):%d/%m/%Y} (dữ liệu đến {s['cuoi']:%d/%m})")
    print(f"{'':<16}{'Tuần này':>16}{'Tuần trước':>16}{'Thay đổi':>11}")
    for ten, k, f in [("Doanh thu (đ)", "tien", so_vn),
                      ("Đơn hoàn thành", "don", so_vn),
                      ("TB mỗi đơn (đ)", "tb", so_vn)]:
        print(f"{ten:<16}{f(nay[k]):>16}{f(truoc[k]):>16}"
              f"{pt(doi(nay[k], truoc[k])):>11}")
    print(f"{'Tỷ lệ hủy':<16}{pt(nay['ty_le_huy']):>16}"
          f"{pt(truoc['ty_le_huy']):>16}   ({nay['huy']}/{nay['tong']} đơn)")
    print(f"Cộng thẳng cột Thành tiền của tuần: {so_vn(s['cong_thang'])} đ "
          f"(thừa {so_vn(s['cong_thang'] - nay['tien'])} đ)")
    print("Doanh thu theo ngày (triệu đồng):")
    print("  " + "  ".join(f"{t} {trieu(v)}" for t, v in zip(THU, nay["ngay"])))
    print("Theo nhân viên:")
    for ten, r in nay["nv"].iterrows():
        print(f"  {ten:<16}{int(r['don']):>3} đơn{so_vn(r['tien']):>13} đ"
              f"{pt(r['dat'], 0):>6}")
    print("Cần chú ý:")
    for c in s["chu_y"]:
        print("  - " + c)
