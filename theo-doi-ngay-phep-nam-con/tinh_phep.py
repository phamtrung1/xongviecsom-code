"""Tính ngày phép năm còn lại của từng nhân viên theo quy định mẫu."""
import sys

import pandas as pd

from quy_dinh import (NAM, NGAY_CHOT, NGAY_LAM_VIEC, NHAC_CON_NHIEU,
                      phep_duoc_huong, tham_nien)


def doc_don(duong_dan: str) -> pd.DataFrame:
    if duong_dan.endswith(".csv"):        # ngày dạng chữ: nói rõ định dạng
        don = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
        for cot in ("Từ ngày", "Đến ngày"):
            don[cot] = pd.to_datetime(don[cot], format="%d/%m/%Y")
        return don
    return pd.read_excel(duong_dan)


def tach_buoi(don: pd.DataFrame, ngay_le: set) -> pd.DataFrame:
    """Mỗi đơn → các buổi nghỉ (0,5 ngày) rơi vào ngày làm việc."""
    dong = []
    for d in don.to_dict("records"):
        buoi = ["Sáng", "Chiều"] if d["Buổi"] == "Cả ngày" else [d["Buổi"]]
        for ngay in pd.date_range(d["Từ ngày"], d["Đến ngày"]):
            if ngay.weekday() not in NGAY_LAM_VIEC or ngay in ngay_le:
                continue
            for b in buoi:
                dong.append({"Mã đơn": d["Mã đơn"], "Mã NV": d["Mã NV"],
                             "Ngày": ngay, "Buổi": b})
    return pd.DataFrame(dong)


def tinh(duong_dan: str = "du_lieu/don_nghi_phep.xlsx"):
    nv = pd.read_excel("du_lieu/nhan_vien.xlsx")
    don = doc_don(duong_dan)
    le = pd.read_csv("du_lieu/ngay_le_2026.csv")["Ngày lễ"]
    ngay_le = set(pd.to_datetime(le, format="%d/%m/%Y"))
    phep = don[(don["Loại nghỉ"] == "Phép năm")
               & (don["Trạng thái"] == "Đã duyệt")
               & don["Mã NV"].isin(nv["Mã NV"])]

    buoi = tach_buoi(phep, ngay_le)
    khoa = ["Mã NV", "Ngày", "Buổi"]
    lap = buoi[buoi.duplicated(khoa, keep=False)]
    buoi = buoi.drop_duplicates(khoa).assign(**{"Số ngày": 0.5})
    buoi["Đã nghỉ"] = buoi["Ngày"].dt.date <= NGAY_CHOT

    tong = buoi.pivot_table(index="Mã NV", columns="Đã nghỉ", aggfunc="sum",
                            values="Số ngày", fill_value=0)
    bang = nv.assign(**{
        "Thâm niên": nv["Ngày vào làm"].dt.date.map(tham_nien),
        "Được hưởng": nv["Ngày vào làm"].dt.date.map(phep_duoc_huong),
        "Đã nghỉ": nv["Mã NV"].map(tong.get(True, {})).fillna(0),
        "Đã duyệt, chưa nghỉ": nv["Mã NV"].map(tong.get(False, {})).fillna(0),
    })
    bang["Còn lại"] = (bang["Được hưởng"] - bang["Đã nghỉ"]
                       - bang["Đã duyệt, chưa nghỉ"])

    van_de = []
    for ma in sorted(set(lap["Mã đơn"])):
        nguoi = lap.loc[lap["Mã đơn"] == ma, "Mã NV"].iloc[0]
        van_de.append((ma, nguoi, "Trùng/chồng ngày với đơn khác"))
    khong_tru = set(phep["Mã đơn"]) - set(buoi["Mã đơn"]) - set(lap["Mã đơn"])
    for ma in sorted(khong_tru):
        nguoi = phep.loc[phep["Mã đơn"] == ma, "Mã NV"].iloc[0]
        van_de.append((ma, nguoi, "Toàn bộ là ngày lễ/cuối tuần"))
    for d in don[~don["Mã NV"].isin(nv["Mã NV"])].itertuples():
        van_de.append((d[1], d[2], "Mã NV không có trong danh sách"))
    for r in bang[bang["Còn lại"] < 0].itertuples():
        van_de.append(("", r[1], f"Vượt phép {-r[-1]:g} ngày".replace(".", ",")))
    kiem_tra = pd.DataFrame(van_de, columns=["Mã đơn", "Mã NV", "Vấn đề"])

    thong_ke = {
        "don": len(don), "nv": len(nv), "phep_duyet": len(phep),
        "cho_duyet": int((don["Trạng thái"] == "Chờ duyệt").sum()),
        "cong_tho": cong_tho(phep),
        "buoi_lap": len(lap) - lap.duplicated(khoa).sum(),
        "da_nghi": bang["Đã nghỉ"].sum(),
        "sap_nghi": bang["Đã duyệt, chưa nghỉ"].sum(),
        "con_nhieu": int((bang["Còn lại"] >= NHAC_CON_NHIEU).sum()),
    }
    return bang, buoi, kiem_tra, thong_ke


def cong_tho(phep: pd.DataFrame) -> float:
    """Cách cộng 'thô': lấy Đến ngày − Từ ngày + 1, nửa buổi tính 0,5."""
    so = (phep["Đến ngày"] - phep["Từ ngày"]).dt.days + 1
    return float(so.where(phep["Buổi"] == "Cả ngày", 0.5).sum())


def vn(x) -> str:
    return f"{x:g}".replace(".", ",")


if __name__ == "__main__":
    from xuat_excel import xuat_bao_cao
    nguon = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/don_nghi_phep.xlsx"
    bang, buoi, kiem_tra, tk = tinh(nguon)
    print(f"Đọc {tk['nv']} nhân viên, {tk['don']} đơn từ {nguon.split('/')[-1]}")
    print(f"Đơn phép năm đã duyệt: {tk['phep_duyet']} "
          f"(chờ duyệt: {tk['cho_duyet']} đơn, chưa tính)")
    print(f"Cộng thô theo đơn: {vn(tk['cong_tho'])} ngày")
    dung = tk["da_nghi"] + tk["sap_nghi"]
    print(f"Bỏ cuối tuần, ngày lễ, buổi trùng: {vn(dung)} ngày "
          f"(bớt {vn(tk['cong_tho'] - dung)} ngày)")
    print(f"  đã nghỉ đến {NGAY_CHOT:%d/%m/%Y}: {vn(tk['da_nghi'])} ngày, "
          f"đã duyệt chưa nghỉ: {vn(tk['sap_nghi'])} ngày")
    print(f"Buổi bị tính hai lần do đơn trùng/chồng: {tk['buoi_lap']} buổi")
    print(f"Còn từ {NHAC_CON_NHIEU} ngày trở lên: {tk['con_nhieu']} người "
          f"(nên nhắc lên lịch nghỉ trước 31/12)")
    print(f"Cần kiểm tra: {len(kiem_tra)} mục")
    for r in kiem_tra.itertuples(index=False):
        print(f"  {r[0] or '—':<7} {r[1]:<6} {r[2]}")
    ten = f"bao_cao_phep_{NAM}.xlsx"
    xuat_bao_cao(bang, buoi, kiem_tra, ten)
    print(f"Đã lưu {ten}: 3 sheet")
