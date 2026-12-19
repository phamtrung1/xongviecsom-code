"""Tính lương tháng từ bảng công: lương ngày công, phụ cấp, khấu trừ.

Chạy:  python tinh_luong.py  [file hồ sơ lương]
"""
import sys

import pandas as pd

import quy_dinh as qd
from xuat_excel import ghi_excel


def tien(x):                       # 1234567 -> "1.234.567"
    return f"{x:,.0f}".replace(",", ".")


def so(x):                         # 19.5 -> "19,5"
    return f"{x:g}".replace(".", ",")


def lam_tron(cot):                 # làm tròn đến đồng, ,5 làm tròn lên
    return ((cot + 0.5) // 1).astype("int64")


# 1. ĐỌC FILE VÀ LÀM SẠCH
def doc(duong_dan, ten_cot, cho_trung=False):
    if duong_dan.endswith(".csv"):
        df = pd.read_csv(duong_dan, dtype=str, encoding="utf-8-sig")
    else:
        df = pd.read_excel(duong_dan)
    thieu = [c for c in ten_cot if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI: {duong_dan} thiếu cột {thieu}. Sửa trong quy_dinh.py")
    df = df.rename(columns=ten_cot)
    goc = df["ma_nv"].astype(str)
    df["ma_nv"] = goc.str.strip().str.upper()      # " nv007 " -> "NV007"
    doi = [f"'{a}' -> '{b}'" for a, b in zip(goc, df["ma_nv"]) if a != b]
    trung = sorted(set(df.loc[df["ma_nv"].duplicated(), "ma_nv"]))
    if trung and not cho_trung:
        sys.exit(f"LỖI: {duong_dan} có mã NV trùng: {trung}.\n"
                 "Gộp tiếp sẽ nhân đôi dòng, trả lương hai lần. "
                 "Sửa file rồi chạy lại.")
    return df, doi


def ep_so(df, cac_cot):            # ô số lưu dạng chữ "19,5" -> 19.5
    da_sua = []
    for c in cac_cot:
        la_chu = df[c].map(lambda v: isinstance(v, str))
        da_sua += [f"{m}: '{v}'"
                   for m, v in df.loc[la_chu, ["ma_nv", c]].values]
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "."),
                              errors="coerce")
        hong = df.loc[df[c].isna(), "ma_nv"]
        if len(hong):
            sys.exit(f"LỖI: cột {c} có ô không đọc được thành số: {list(hong)}")
    return da_sua


# 2. GỘP BA NGUỒN THEO MÃ NV, GIỮ LẠI CẢ DÒNG KHÔNG KHỚP
def gop(cong, ho_so, tam_ung):
    g = cong.merge(ho_so, on="ma_nv", how="outer", indicator="nguon")
    g["ho_ten"] = g["ho_ten"].fillna(g["ho_ten_hs"])
    g["tam_ung"] = g["ma_nv"].map(tam_ung).fillna(0)
    return g


# 3. TÍNH LƯƠNG TỪNG NGƯỜI
def tinh(g, cong_chuan):
    t = g[["ma_nv", "ho_ten", "phong"]].copy()
    t["ngay_huong"] = g["di_lam"] + g["phep"]       # nghỉ phép vẫn hưởng lương
    t["luong_ngay_cong"] = lam_tron(g["luong_chinh"] / cong_chuan
                                    * t["ngay_huong"])
    t["phu_cap"] = (g["trach_nhiem"] + g["xang_xe"]).astype("int64")  # cố định
    t["an_trua"] = lam_tron(g["di_lam"] * qd.AN_TRUA_MOT_NGAY)
    du = (g["khong_luong"] == 0) & (g["lan_muon"] <= qd.CHUYEN_CAN_MUON_TOI_DA)
    t["chuyen_can"] = du.astype(int) * qd.CHUYEN_CAN
    t["thu_nhap"] = t[["luong_ngay_cong", "phu_cap", "an_trua",
                       "chuyen_can"]].sum(axis=1)
    t["bao_hiem"] = sum(lam_tron(g["luong_bh"] * ty_le)   # từng khoản riêng
                        for ty_le in qd.TY_LE_BH.values())
    t["tam_ung"] = g["tam_ung"].astype("int64")
    t["khau_tru"] = t["bao_hiem"] + t["tam_ung"]
    t["thuc_linh"] = t["thu_nhap"] - t["khau_tru"]
    return t


# 4. TÁCH NHỮNG DÒNG KHÔNG ĐƯỢC TỰ ĐOÁN
def ly_do(r, cong_chuan):
    tong = r.di_lam + r.phep + r.khong_luong
    if r.nguon == "left_only":
        ld = "Có bảng công, chưa có hồ sơ lương"
    elif r.nguon == "right_only":
        ld = "Có hồ sơ, không có bảng công"
    elif tong != cong_chuan:
        ld = f"Tổng ngày {so(tong)}, khác công chuẩn {cong_chuan}"
    else:
        return ""
    return ld + (f"; tạm ứng {tien(r.tam_ung)} chưa trừ" if r.tam_ung else "")


TEN_COT = {"ma_nv": "Mã NV", "ho_ten": "Họ tên", "phong": "Phòng ban",
           "ngay_huong": "Ngày hưởng lương", "luong_ngay_cong": "Lương ngày công",
           "phu_cap": "Phụ cấp cố định", "an_trua": "Ăn trưa",
           "chuyen_can": "Chuyên cần", "thu_nhap": "Tổng thu nhập",
           "bao_hiem": "BH người lao động", "tam_ung": "Tạm ứng",
           "khau_tru": "Tổng khấu trừ", "thuc_linh": "Thực lĩnh"}

# 5. CHẠY: ĐỌC -> LÀM SẠCH -> GỘP -> TÍNH -> TÁCH CA CẦN KIỂM TRA -> EXCEL
file_ho_so = sys.argv[1] if len(sys.argv) > 1 else qd.FILE_HO_SO
dau = pd.to_datetime("01/" + qd.THANG, format="%d/%m/%Y")
le = set(pd.to_datetime(qd.NGAY_LE, format="%d/%m/%Y"))
cong_chuan = sum(d.weekday() in qd.NGAY_LAM_VIEC and d not in le
                 for d in pd.date_range(dau, periods=dau.days_in_month))
print(f"Tháng {qd.THANG}: công chuẩn {cong_chuan} ngày (thứ Hai–thứ Sáu)")

cong, doi1 = doc(qd.FILE_CONG, qd.COT_CONG)
ho_so, doi2 = doc(file_ho_so, qd.COT_HO_SO)
tu, doi3 = doc(qd.FILE_TAM_UNG, {"Mã NV": "ma_nv", "Số tiền": "so_tien"},
               cho_trung=True)            # một người có thể tạm ứng nhiều lần
tam_ung = tu["so_tien"].astype("int64").groupby(tu["ma_nv"]).sum()
print(f"Đọc: bảng công {len(cong)} dòng | hồ sơ {len(ho_so)} dòng | "
      f"tạm ứng {len(tu)} khoản")
doi = doi1 + doi2 + doi3
print(f"Chuẩn hóa {len(doi)} mã NV: " + ", ".join(doi))
chu = ep_so(cong, ["di_lam", "phep", "khong_luong", "lan_muon"])
print(f"Đổi {len(chu)} ô số đang lưu dạng chữ: " + ", ".join(chu))

g = gop(cong, ho_so, tam_ung)
dem = g["nguon"].value_counts()
print(f"Gộp theo mã NV: {dem['both']} khớp | {dem['left_only']} chỉ có "
      f"bảng công | {dem['right_only']} chỉ có hồ sơ")

g["ly_do"] = [ly_do(r, cong_chuan) for r in g.itertuples()]
ok = g[g["ly_do"] == ""].reset_index(drop=True)
bang = tinh(ok, cong_chuan)
am = bang["thuc_linh"] < 0
if am.any():
    sys.exit(f"LỖI: thực lĩnh âm ở {list(bang.loc[am, 'ma_nv'])}. "
             "Kiểm tra tạm ứng.")
kt = g[g["ly_do"] != ""]
can_kt = pd.DataFrame({"Mã NV": kt["ma_nv"], "Họ tên": kt["ho_ten"],
                       "Lý do": kt["ly_do"], "Nhân sự xác nhận": ""})
tham_so = pd.DataFrame({"Mục": ["Tháng", "Công chuẩn", "Lương ngày công",
                                "Ăn trưa", "Chuyên cần", "Bảo hiểm", "Lưu ý"],
                        "Nội dung": [
    qd.THANG, f"{cong_chuan} ngày (thứ Hai–thứ Sáu, trừ ngày lễ)",
    "Lương chính / công chuẩn x (ngày đi làm + nghỉ phép), làm tròn đồng",
    f"{tien(qd.AN_TRUA_MOT_NGAY)} đồng x ngày đi làm",
    f"{tien(qd.CHUYEN_CAN)} đồng nếu không nghỉ không lương và đi muộn "
    f"không quá {qd.CHUYEN_CAN_MUON_TOI_DA} lần",
    " + ".join(f"{k} {so(v * 100)}%" for k, v in qd.TY_LE_BH.items())
    + " x lương đóng BH (tỷ lệ MẪU)",
    "Quy định MẪU. Chưa tính thuế TNCN, tăng ca. Kế toán duyệt trước khi trả."]})
ten_file = f"bang_luong_T{qd.THANG.replace('/', '_')}.xlsx"
cac_sheet = {"Bảng lương": bang.rename(columns=TEN_COT),
             "Cần kiểm tra": can_kt, "Tham số": tham_so}
ghi_excel(ten_file, cac_sheet)

# 6. IN TÓM TẮT ĐỂ SOÁT NHANH
t = bang.sum(numeric_only=True)
print(f"--- Bảng lương: {len(bang)} người tính xong ---")
print(f"Lương ngày công {tien(t.luong_ngay_cong):>14} | phụ cấp cố định "
      f"{tien(t.phu_cap):>11}")
print(f"Ăn trưa         {tien(t.an_trua):>14} | chuyên cần "
      f"{tien(t.chuyen_can):>16} ({(bang['chuyen_can'] > 0).sum()} người)")
print(f"Tổng thu nhập   {tien(t.thu_nhap):>14}")
print(f"Khấu trừ BH     {tien(t.bao_hiem):>14} | tạm ứng {tien(t.tam_ung):>19}")
print(f"Thực lĩnh       {tien(t.thuc_linh):>14}")
print(f"--- Cần kiểm tra: {len(can_kt)} trường hợp, chưa tính lương ---")
for r in kt.itertuples():
    print(f"  {r.ma_nv}  {r.ly_do}")
chua_tru = tam_ung.drop(bang["ma_nv"], errors="ignore")
print(f"Đối chiếu tạm ứng: cả file {tien(tam_ung.sum())} = đã trừ "
      f"{tien(t.tam_ung)}")
print(f"  + chưa trừ {tien(chua_tru.sum())} ({', '.join(chua_tru.index)})")
print(f"Đã ghi {ten_file}: " + ", ".join(cac_sheet))
print("Lưu ý: quy định MẪU; chưa tính thuế TNCN và tăng ca.")
