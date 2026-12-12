"""Tính bảng công tháng từ file máy chấm công (.csv hoặc .xlsx).

Chạy:  python tinh_cong.py  [đường dẫn file]
"""
import sys

import pandas as pd

import quy_dinh as qd
from xuat_excel import ghi_excel


def phut(hhmm):                  # "08:00" -> 480 phút tính từ 0 giờ
    gio, ph = hhmm.split(":")
    return int(gio) * 60 + int(ph)


VAO, RA = phut(qd.CA_VAO), phut(qd.CA_RA)
TRUA_A, TRUA_B = phut(qd.NGHI_TRUA[0]), phut(qd.NGHI_TRUA[1])
LE = set(pd.to_datetime(qd.NGAY_LE, format="%d/%m/%Y"))


def phut_lam(tu, den):           # số phút từ "tu" đến "den", trừ nghỉ trưa
    if den <= tu:
        return 0
    trua = max(0, min(den, TRUA_B) - max(tu, TRUA_A))
    return den - tu - trua


def lam_tron(p):                 # làm tròn xuống theo khối 15 phút
    return p // qd.LAM_TRON_TANG_CA * qd.LAM_TRON_TANG_CA


def so(x):                       # in số kiểu Việt Nam: 1234.5 -> 1.234,5
    s = f"{x:,.2f}".rstrip("0").rstrip(".")
    return s.replace(",", " ").replace(".", ",").replace(" ", ".")


# 1. ĐỌC FILE, KIỂM TRA TÊN CỘT VÀ ĐỊNH DẠNG NGÀY GIỜ
def doc_file(duong_dan):
    if duong_dan.endswith(".xlsx"):
        df = pd.read_excel(duong_dan)
    else:
        df = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
    thieu = [c for c in qd.COT if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: file thiếu cột {thieu}. Sửa mục COT trong quy_dinh.py")
    df = df.rename(columns=qd.COT)[list(qd.COT.values())]
    df["ma_nv"] = df["ma_nv"].astype(str)
    if pd.api.types.is_datetime64_any_dtype(df["luc"]):
        luc = df["luc"]                  # ô Excel đã là ngày giờ thật
    else:
        luc = pd.to_datetime(df["luc"], format=qd.DINH_DANG, errors="coerce")
    sai = df.loc[luc.isna(), "luc"]
    if len(sai):
        sys.exit(f"LỖI: {so(len(sai))}/{so(len(df))} dòng có ngày giờ sai "
                 f"định dạng, ví dụ '{sai.iloc[0]}'.\n"
                 "Script cần dạng ngày/tháng/năm giờ:phút:giây, "
                 "ví dụ 05/10/2026 07:58:12.\n"
                 "Hãy xuất lại file từ máy chấm công, hoặc sửa DINH_DANG.")
    df["luc"] = luc
    return df


# 2. LÀM SẠCH: BỎ CHẤM TRÙNG, LẦN CHẤM SAU NỬA ĐÊM TÍNH CHO HÔM TRƯỚC
def lam_sach(df):
    df = df.sort_values(["ma_nv", "luc"])
    cach = df.groupby("ma_nv")["luc"].diff()
    trung = cach < pd.Timedelta(minutes=qd.CHAM_TRUNG)
    df = df[~trung].copy()
    lui = pd.Timedelta(hours=qd.GIO_QUA_DEM)
    df["ngay"] = (df["luc"] - lui).dt.normalize()
    giay = (df["luc"] - df["ngay"]).dt.total_seconds()
    df["phut"] = (giay // 60).astype(int)       # phút kể từ 0 giờ ngày công
    df["qua_dem"] = df["luc"].dt.normalize() > df["ngay"]
    df["gio"] = df["luc"].dt.strftime("%H:%M").where(
        ~df["qua_dem"], df["luc"].dt.strftime("%H:%M (hôm sau)"))
    ngoai = df[df["ngay"].dt.strftime("%m/%Y") != qd.THANG]
    if len(ngoai):
        sys.exit(f"LỖI: {len(ngoai)} lần chấm không thuộc tháng {qd.THANG}, "
                 f"ví dụ {ngoai['luc'].iloc[0]:%d/%m/%Y %H:%M}.\n"
                 "Kiểm tra định dạng ngày hoặc khoảng thời gian xuất file.")
    return df, int(trung.sum())


# 3. TÍNH TỪNG NGÀY: ĐI MUỘN, VỀ SỚM, TĂNG CA, QUÊN CHẤM
def loai_ngay(ngay):
    if ngay in LE:
        return "lễ"
    return "thường" if ngay.weekday() in qd.NGAY_LAM_VIEC else "nghỉ"


def tinh_ngay(r):
    kq = dict(cong=0, muon=0, som=0, tc_thuong=0, tc_nghi=0, tc_le=0,
              quen=0, van_de="")
    if r.so_lan == 1:                    # chỉ 1 lần chấm: không tự đoán
        kq["quen"] = 1
        kq["van_de"] = "Quên chấm ra" if r.vao < TRUA_A else "Quên chấm vào"
        return kq
    if r.loai == "thường":
        kq["cong"] = 1
        muon = phut_lam(VAO, r.vao)
        kq["muon"] = muon if muon > qd.TRE_CHO_PHEP else 0
        kq["som"] = phut_lam(r.ra, RA)
        if r.ra - RA >= qd.TANG_CA_TOI_THIEU:
            kq["tc_thuong"] = lam_tron(r.ra - RA)
        if kq["som"] >= qd.VE_SOM_CAN_XEM:
            kq["van_de"] = f"Về sớm {kq['som']} phút"
    else:                                # ngày nghỉ hằng tuần hoặc ngày lễ
        cot = "tc_le" if r.loai == "lễ" else "tc_nghi"
        kq[cot] = lam_tron(phut_lam(r.vao, r.ra))
    if r.qua_dem:
        kq["van_de"] = "Chấm qua nửa đêm"
    return kq


def tinh_cac_ngay(df):
    ngay = (df.groupby(["ma_nv", "ho_ten", "ngay"])
              .agg(vao=("phut", "min"), ra=("phut", "max"),
                   so_lan=("phut", "size"), qua_dem=("qua_dem", "any"),
                   cac_lan=("gio", ", ".join))
              .reset_index())
    ngay["loai"] = ngay["ngay"].map(loai_ngay)
    kq = pd.DataFrame([tinh_ngay(r) for r in ngay.itertuples()])
    return pd.concat([ngay, kq], axis=1)


# 4. TỔNG HỢP: MỖI NHÂN VIÊN MỘT DÒNG
TEN_COT = {"ma_nv": "Mã NV", "ho_ten": "Họ tên", "ngay_cong": "Ngày công",
           "vang": "Ngày vắng", "lan_muon": "Lần đi muộn",
           "phut_muon": "Phút đi muộn", "phut_som": "Phút về sớm",
           "quen": "Lần quên chấm", "tc_thuong": "Giờ TC ngày thường",
           "tc_nghi": "Giờ TC ngày nghỉ", "tc_le": "Giờ TC ngày lễ"}


def tong_hop(ngay, so_ngay_lam):
    ngay["co_mat"] = (ngay["loai"] == "thường").astype(int)
    bang = (ngay.groupby(["ma_nv", "ho_ten"])
              .agg(ngay_cong=("cong", "sum"), co_mat=("co_mat", "sum"),
                   lan_muon=("muon", lambda s: int((s > 0).sum())),
                   phut_muon=("muon", "sum"), phut_som=("som", "sum"),
                   quen=("quen", "sum"), tc_thuong=("tc_thuong", "sum"),
                   tc_nghi=("tc_nghi", "sum"), tc_le=("tc_le", "sum"))
              .reset_index())
    bang.insert(3, "vang", so_ngay_lam - bang.pop("co_mat"))
    for c in ["tc_thuong", "tc_nghi", "tc_le"]:
        bang[c] = bang[c] / 60                       # phút -> giờ
    return bang


def bang_kiem_tra(ngay):
    x = ngay[ngay["van_de"] != ""].sort_values(["ngay", "ma_nv"])
    return pd.DataFrame({"Mã NV": x["ma_nv"], "Họ tên": x["ho_ten"],
                         "Ngày": x["ngay"].dt.strftime("%d/%m/%Y"),
                         "Các lần chấm": x["cac_lan"], "Vấn đề": x["van_de"],
                         "Nhân sự xác nhận": ""})


def bang_chi_tiet(ngay):
    return pd.DataFrame({"Mã NV": ngay["ma_nv"], "Họ tên": ngay["ho_ten"],
                         "Ngày": ngay["ngay"].dt.strftime("%d/%m/%Y"),
                         "Loại ngày": ngay["loai"],
                         "Các lần chấm": ngay["cac_lan"],
                         "Phút muộn": ngay["muon"], "Phút về sớm": ngay["som"],
                         "Phút tăng ca": ngay[["tc_thuong", "tc_nghi",
                                               "tc_le"]].sum(axis=1),
                         "Vấn đề": ngay["van_de"]})


def bang_ghi_chu(duong_dan, so_ngay_lam):        # sheet ghi lại quy định
    return pd.DataFrame({"Mục": [
        "Dữ liệu", "Ca làm", "Đi muộn", "Tăng ca", "Ngày công", "Lưu ý",
        "Tham khảo"], "Nội dung": [
        f"{duong_dan}, tháng {qd.THANG}",
        f"{qd.CA_VAO}-{qd.CA_RA}, nghỉ trưa "
        f"{qd.NGHI_TRUA[0]}-{qd.NGHI_TRUA[1]}",
        f"trễ quá {qd.TRE_CHO_PHEP} phút thì tính đủ số phút trễ",
        f"từ {qd.TANG_CA_TOI_THIEU} phút sau giờ hết ca, làm tròn xuống "
        f"{qd.LAM_TRON_TANG_CA} phút",
        f"chuẩn {so_ngay_lam} ngày; chưa gồm ngày quên chấm (chờ xác nhận)",
        "Quy định MẪU. File chỉ tính SỐ GIỜ, không phải bảng lương.",
        "Điều 98 Bộ luật Lao động 2019: tiền lương làm thêm giờ ít nhất "
        "150% (ngày thường), 200% (ngày nghỉ hằng tuần), 300% (ngày nghỉ "
        "lễ, tết, ngày nghỉ có hưởng lương). Nhân sự, kế toán xác nhận."]})


# 5. CHẠY: ĐỌC -> LÀM SẠCH -> TÍNH TỪNG NGÀY -> TỔNG HỢP -> GHI EXCEL
mac_dinh = "du_lieu/cham_cong_T10_2026.csv"
duong_dan = sys.argv[1] if len(sys.argv) > 1 else mac_dinh
print(f"Quy định mẫu: ca {qd.CA_VAO}-{qd.CA_RA}, nghỉ trưa "
      f"{qd.NGHI_TRUA[0]}-{qd.NGHI_TRUA[1]}, cho trễ {qd.TRE_CHO_PHEP} phút")
print(f"Tăng ca: từ {qd.TANG_CA_TOI_THIEU} phút sau giờ hết ca, "
      f"làm tròn xuống {qd.LAM_TRON_TANG_CA} phút")
df = doc_file(duong_dan)
print(f"Đọc {duong_dan}: {so(len(df))} lần chấm, "
      f"{df['ma_nv'].nunique()} nhân viên")
df, so_trung = lam_sach(df)
print(f"Bỏ {so_trung} lần chấm trùng (cách nhau dưới {qd.CHAM_TRUNG} phút)")
print(f"{df['qua_dem'].sum()} lần chấm trước {qd.GIO_QUA_DEM} giờ sáng "
      "được tính cho ngày hôm trước")

dau = pd.to_datetime("01/" + qd.THANG, format="%d/%m/%Y")
lich = [loai_ngay(d) for d in pd.date_range(dau, periods=dau.days_in_month)]
so_ngay_lam = lich.count("thường")
print(f"Tháng {qd.THANG}: {so_ngay_lam} ngày làm việc, {lich.count('nghỉ')} "
      f"ngày nghỉ hằng tuần, {lich.count('lễ')} ngày lễ")

ngay = tinh_cac_ngay(df)
bang = tong_hop(ngay, so_ngay_lam)
kiem_tra = bang_kiem_tra(ngay)
cac_sheet = {"Bảng công": bang.rename(columns=TEN_COT),
             "Cần kiểm tra": kiem_tra,
             "Chi tiết ngày": bang_chi_tiet(ngay),
             "Ghi chú": bang_ghi_chu(duong_dan, so_ngay_lam)}
ten_file = f"bang_cong_T{qd.THANG.replace('/', '_')}.xlsx"
ghi_excel(ten_file, cac_sheet)

# 6. IN TÓM TẮT ĐỂ SOÁT NHANH
t = bang.sum(numeric_only=True)
print(f"--- Cộng cả tháng, {len(bang)} nhân viên ---")
print(f"Ngày công {so(t.ngay_cong)} | vắng {so(t.vang)} | "
      f"quên chấm {so(t.quen)} lần")
print(f"Đi muộn {so(t.lan_muon)} lượt, {so(t.phut_muon)} phút | "
      f"về sớm {so(t.phut_som)} phút")
print(f"Tăng ca: ngày thường {so(t.tc_thuong)} giờ, ngày nghỉ "
      f"{so(t.tc_nghi)} giờ, ngày lễ {so(t.tc_le)} giờ")
nhom = kiem_tra["Vấn đề"].str.replace(
    r" \d+ phút$", f" từ {qd.VE_SOM_CAN_XEM} phút", regex=True)
print(f"--- Cần nhân sự kiểm tra: {len(kiem_tra)} trường hợp ---")
for ten, n in nhom.value_counts().items():
    print(f"  {ten:<24}{n:>3}")
print(f"Đã ghi {ten_file}, gồm {len(cac_sheet)} sheet:")
print("  " + ", ".join(cac_sheet))
print("Lưu ý: chỉ tính SỐ GIỜ. Hệ số lương làm thêm theo Điều 98 BLLĐ 2019")
print("(ít nhất 150% ngày thường, 200% ngày nghỉ hằng tuần, 300% ngày lễ)")
print("do nhân sự, kế toán áp dụng sau khi đối chiếu phiếu tăng ca.")
