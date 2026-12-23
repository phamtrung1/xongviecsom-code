"""Tổng hợp file CSV câu trả lời khảo sát thành báo cáo Excel có biểu đồ.
Cách chạy: python tong_hop.py [đường dẫn file CSV]"""
import sys

import pandas as pd

import cau_hinh as ch
from xuat_excel import ghi_bao_cao


def so(x, le=1):                          # 69.94 -> "69,9" (kiểu Việt Nam)
    return f"{x:,.{le}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def dung(*dong):                          # in lý do rồi dừng, không tính tiếp
    print(*dong, sep="\n")
    sys.exit(1)


def doc_phieu(duong_dan):
    df = pd.read_csv(duong_dan, dtype=str, keep_default_na=False)
    thieu = [c for c in ch.COT if c not in df.columns]
    if thieu:
        la = [f"  + có trong file:  {c}" for c in df.columns if c not in ch.COT]
        dung(f"DỪNG: file thiếu {len(thieu)} câu hỏi so với cau_hinh.py",
             *[f"  - không tìm thấy: {c}" for c in thieu], *la,
             "Câu hỏi trên Form bị sửa chữ? Cập nhật COT rồi chạy lại.")
    df = df[list(ch.COT)].rename(columns=ch.COT)
    goc = df["thoi_gian"]
    df["thoi_gian"] = pd.to_datetime(goc, format=ch.DINH_DANG_GIO,
                                     errors="coerce")
    if df["thoi_gian"].isna().any():
        dung(f"DỪNG: dấu thời gian sai định dạng, ví dụ: "
             f"{goc[df['thoi_gian'].isna()].iloc[0]}")
    for c in ch.THANG_DIEM:               # chỉ nhận 1-5 hoặc ô trống
        sai = (df[c] != "") & ~df[c].isin(list("12345"))
        if sai.any():
            dung(f"DỪNG: cột {c} có giá trị lạ: {df.loc[sai, c].iloc[0]}")
        df[c] = pd.to_numeric(df[c], errors="coerce")   # ô trống -> rỗng
    return df


def lam_sach(df, nhan_su):
    goc = df["ma_nv"]
    df["ma_nv"] = goc.str.upper().str.replace(r"\s+", "", regex=True)
    so_ma_lech = int((goc != df["ma_nv"]).sum())
    mo = pd.to_datetime(ch.NGAY_MO, format="%d/%m/%Y")
    het = pd.to_datetime(ch.NGAY_DONG, format="%d/%m/%Y") + pd.Timedelta(days=1)
    ngoai = (df["thoi_gian"] < mo) | (df["thoi_gian"] >= het)
    loai_1 = df[ngoai].assign(ly_do="Gửi ngoài thời gian khảo sát")
    df = df[~ngoai].sort_values("thoi_gian")
    cu = df["ma_nv"].duplicated(keep="last")          # giữ phiếu mới nhất
    loai_2 = df[cu].assign(ly_do="Phiếu cũ, người này đã gửi lại")
    df = df[~cu]
    la = ~df["ma_nv"].isin(nhan_su["Mã NV"])          # giữ lại, nhưng báo
    xem = df[la].assign(ly_do="Mã NV không có trong danh sách (vẫn tính)")
    dem = {"ma_lech": so_ma_lech, "ngoai": len(loai_1), "cu": len(loai_2),
           "la": len(xem)}
    return df, pd.concat([loai_1, loai_2, xem]), dem


def tach_lua_chon(o):
    """Tách ô hộp kiểm theo danh sách lựa chọn, KHÔNG tách theo dấu phẩy."""
    chon, con_lai = [], o
    for lc in ch.LUA_CHON_DAO_TAO:
        if lc in con_lai:
            chon.append(lc)
            con_lai = con_lai.replace(lc, "")
    khac = con_lai.strip(" ,")                        # phần tự ghi ở ô Khác
    return chon + ([f"Khác: {khac}"] if khac else [])


def ty_le_phan_hoi(df, nhan_su):
    thu_tu = list(dict.fromkeys(nhan_su["Phòng ban"]))
    bang = pd.DataFrame({"Phiếu hợp lệ": df["phong_ban"].value_counts(),
                         "Nhân sự": nhan_su["Phòng ban"].value_counts()})
    bang = bang.reindex(thu_tu).fillna(0).astype(int)
    bang.loc["Toàn công ty"] = bang.sum()
    bang["Tỷ lệ (%)"] = (bang["Phiếu hợp lệ"] / bang["Nhân sự"] * 100).round(1)
    return bang.rename_axis("Phòng ban").reset_index()


def muc_hai_long(df):
    dong = []
    for c, ten in ch.THANG_DIEM.items():
        d = df[c].dropna()                            # ô trống không tính
        dong.append([ten, len(d), int(df[c].isna().sum()), round(d.mean(), 2),
                     round((d >= ch.HAI_LONG_TU).mean() * 100, 1)])
    return pd.DataFrame(dong, columns=["Câu hỏi", "Số trả lời", "Bỏ trống",
                                       "Điểm TB", "Hài lòng (%)"])


def hai_long_phong_ban(df, nhan_su):
    cot = list(ch.THANG_DIEM)
    hl = df[cot].ge(ch.HAI_LONG_TU).astype(float).where(df[cot].notna())
    bang = (hl.groupby(df["phong_ban"]).mean() * 100).round(1)
    bang = bang.reindex(list(dict.fromkeys(nhan_su["Phòng ban"])))
    return bang.rename(columns=ch.THANG_DIEM).rename_axis("Phòng ban") \
               .reset_index()


def nhu_cau_dao_tao(df):
    chon = df["chu_de"].map(tach_lua_chon).explode().dropna()
    nhom = chon.where(~chon.str.startswith("Khác: "), "Khác (tự ghi)")
    bang = nhom.value_counts().rename_axis("Chủ đề") \
               .reset_index(name="Số người chọn")
    bang["Tỷ lệ (%)"] = (bang["Số người chọn"] / len(df) * 100).round(1)
    return bang


def main():
    duong_dan = sys.argv[1] if len(sys.argv) > 1 else ch.FILE_KHAO_SAT
    nhan_su = pd.read_csv(ch.FILE_NHAN_SU, dtype=str)
    tho = doc_phieu(duong_dan)
    print(f"Đọc {duong_dan}: {len(tho)} dòng, đủ {len(ch.COT)} câu hỏi")
    df, can_kt, dem = lam_sach(tho, nhan_su)
    print(f"  chuẩn hóa {dem['ma_lech']} mã NV gõ lệch (chữ thường, dấu cách)")
    print(f"  bỏ {dem['ngoai']} phiếu gửi ngoài {ch.NGAY_MO}–{ch.NGAY_DONG}")
    print(f"  bỏ {dem['cu']} phiếu cũ của người gửi 2 lần (giữ phiếu mới nhất)")
    print(f"  còn {len(df)} phiếu hợp lệ; {dem['la']} mã NV lạ"
          " đưa vào sheet Cần kiểm tra")

    tl = ty_le_phan_hoi(df, nhan_su)
    print("Tỷ lệ phản hồi:")
    for _, r in tl.iterrows():
        print(f"  {r['Phòng ban']:<22}{r['Phiếu hợp lệ']:>4}/"
              f"{r['Nhân sự']:<4}{so(r['Tỷ lệ (%)']):>6}%")
    hl = muc_hai_long(df)
    print("Mức hài lòng (thang 1–5, ô trống không tính):")
    for _, r in hl.iterrows():
        print(f"  {r['Câu hỏi']:<21}TB {so(r['Điểm TB'], 2)}   hài lòng "
              f"{so(r['Hài lòng (%)']):>5}%   ({r['Bỏ trống']} ô trống)")
    nc = nhu_cau_dao_tao(df)
    print("Nhu cầu đào tạo (số người chọn):")
    for _, r in nc.iterrows():
        print(f"  {r['Chủ đề']:<33}{r['Số người chọn']:>4}"
              f"{so(r['Tỷ lệ (%)']):>7}%")

    sach = df.assign(thoi_gian=df["thoi_gian"].dt.strftime("%d/%m/%Y %H:%M"))
    ten_cot = {v: k for k, v in ch.COT.items()}
    cac_bang = {
        "Tỷ lệ phản hồi": tl,
        "Mức hài lòng": hl,
        "Hài lòng theo phòng ban": hai_long_phong_ban(df, nhan_su),
        "Nhu cầu đào tạo": nc,
        "Hình thức học": df["hinh_thuc"].value_counts()
                         .rename_axis("Hình thức").reset_index(name="Số người"),
        "Góp ý": df.loc[df["gop_y"] != "", ["phong_ban", "gop_y"]]
                   .rename(columns={"phong_ban": "Phòng ban", "gop_y": "Góp ý"}),
        "Cần kiểm tra": can_kt.assign(thoi_gian=can_kt["thoi_gian"]
                                      .dt.strftime("%d/%m/%Y %H:%M"))
                        [["ly_do", "thoi_gian", "ma_nv", "phong_ban"]]
                        .rename(columns={"ly_do": "Lý do", **ten_cot}),
        "Dữ liệu sạch": sach.rename(columns=ten_cot),
    }
    bieu_do = [
        ("Tỷ lệ phản hồi", dict(tieu_de="Tỷ lệ phản hồi theo phòng ban (%)",
                                cot_dau=4, cot_cuoi=4, o_dat="F2",
                                bo_dong_cuoi=True)),
        ("Hài lòng theo phòng ban", dict(tieu_de="Tỷ lệ hài lòng (%)",
                                         cot_dau=2, cot_cuoi=4, o_dat="F2")),
        ("Nhu cầu đào tạo", dict(tieu_de="Số người muốn học", cot_dau=2,
                                 cot_cuoi=2, o_dat="E2", ngang=True)),
    ]
    ghi_bao_cao(ch.FILE_BAO_CAO, cac_bang, bieu_do)
    print(f"Đã ghi {ch.FILE_BAO_CAO}: {len(cac_bang)} sheet, "
          f"{len(bieu_do)} biểu đồ")


if __name__ == "__main__":
    main()
