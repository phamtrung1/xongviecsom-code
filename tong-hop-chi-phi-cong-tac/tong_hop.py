"""Đọc mọi phiếu đề nghị công tác phí trong một thư mục, làm sạch, kiểm tra
theo quy định mẫu, rồi ghi bảng thanh toán ra file Excel."""
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

import quy_dinh as qd
from xuat_excel import ghi_excel

THU_MUC = sys.argv[1] if len(sys.argv) > 1 else "phieu"
FILE_RA = f"cong_tac_phi_T{qd.KY[:2]}_{qd.KY[3:]}.xlsx"
so = lambda x: f"{x:,}".replace(",", ".")


class LoiCauTruc(Exception):
    """Phiếu không đúng mẫu: dừng hẳn, không đoán."""


def bo_dau(s):
    s = unicodedata.normalize("NFD", str(s)).replace("đ", "d")
    s = s.replace("Đ", "D")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


def doc_tien(v):
    if isinstance(v, (int, float)):
        return int(round(v))
    kq = re.fullmatch(r"(\d{1,3}(?:[.,]\d{3})+|\d+)\s*(?:đ|đồng|vnđ|vnd)?",
                      str(v or "").strip(), re.I)
    return int(re.sub(r"\D", "", kq.group(1))) if kq else None


def doc_ngay(v):
    if isinstance(v, datetime):
        return v.date()
    try:
        return datetime.strptime(str(v).strip(), qd.DINH_DANG_NGAY).date()
    except ValueError:
        return None


def doc_phieu(duong_dan):
    ws = load_workbook(duong_dan, data_only=True).active
    dau, dong, co_bang = {}, [], False
    for hang in ws.iter_rows(values_only=True):
        a, b, c, d = (list(hang) + [None] * 4)[:4]
        if not co_bang:
            if a in qd.NHAN:
                dau[a] = b
            co_bang = a == "Loại chi phí"
        elif a is not None and str(a).strip() == "Cộng":
            dau["Cộng"] = c
        elif a is not None or c is not None:
            dong.append({"loai": a, "dien_giai": b, "tien": c, "ct": d})
    thieu = [x for x in qd.NHAN if x not in dau]
    if thieu or not co_bang:
        raise LoiCauTruc(f"{duong_dan.name}: thiếu mục "
                         f"{', '.join(thieu) or 'Loại chi phí'}")
    return dau, dong


# ---------------------------------------------------------------- đọc
tep = sorted(Path(THU_MUC).glob("*.xlsx"))
tam = [t for t in tep if t.name.startswith("~$")]
tep = [t for t in tep if t not in tam]
print("Quy định mẫu (công ty giả định), kỳ " + qd.KY + ":")
print(f"  Phụ cấp lưu trú {so(qd.PHU_CAP_NGAY)} đồng/ngày; "
      f"từ {so(qd.NGUONG_CHUNG_TU)} đồng phải có chứng từ")
print("  Trần khách sạn mỗi đêm: 1.000.000 (Hà Nội, TP.HCM),")
print("  900.000 (Đà Nẵng), nơi khác 700.000")
try:
    doc = [doc_phieu(t) for t in tep]
except LoiCauTruc as loi:
    print(f"DỪNG: {loi}")
    print("Phiếu không đúng mẫu, không tính tiếp trên dữ liệu thiếu.")
    sys.exit(1)
print(f"Đọc thư mục {THU_MUC}: {len(doc)} phiếu, bỏ qua {len(tam)} file tạm")

# ---------------------------------------------------------------- làm sạch
chung_tu_phieu = {}
for dau, dong in doc:
    for d in dong:
        ct = str(d["ct"] or "").strip().upper()
        d["ct"] = ct
        if ct:
            chung_tu_phieu.setdefault(ct, set()).add(dau["Mã phiếu"])
trung = {ct for ct, ds in chung_tu_phieu.items() if len(ds) > 1}

dem, van_de, chi_tiet, bang, loai_phieu = Counter(), [], [], [], []
for dau, dong in doc:
    ma, ten = dau["Mã phiếu"], dau["Họ tên"]
    chu = isinstance(dau["Từ ngày"], str) or isinstance(dau["Đến ngày"], str)
    tu, den = doc_ngay(dau["Từ ngày"]), doc_ngay(dau["Đến ngày"])
    if tu is None or den is None or den < tu:
        loai_phieu.append(ma)
        van_de.append([ma, ten, "", None, "", "Đến ngày trước Từ ngày"
                       if tu and den else "Ngày không đọc được", None])
        continue
    dem["ngay_chu"] += chu
    so_ngay = (den - tu).days + 1
    tran = qd.TRAN_DEM.get(dau["Nơi đến"], qd.TRAN_MAC_DINH) * (so_ngay - 1)
    con_tran, tong_dong = tran, 0
    for d in dong:
        tien = doc_tien(d["tien"])
        loai = qd.LOAI.get(bo_dau(d["loai"]))
        dem["tien_chu"] += isinstance(d["tien"], str) and tien is not None
        dem["loai_lech"] += loai is not None and loai != d["loai"]
        ly_do, duyet = "", tien or 0
        if tien is None:
            ly_do = "Số tiền không đọc được"
        elif loai is None:
            ly_do = "Loại chi phí lạ"
        elif d["ct"] in trung:
            ly_do = "Trùng chứng từ"
        elif tien >= qd.NGUONG_CHUNG_TU and not d["ct"]:
            ly_do = "Thiếu chứng từ"
        elif loai == "Khách sạn":
            duyet = min(tien, con_tran)
            con_tran -= duyet
            if duyet < tien:
                ly_do = "Vượt trần khách sạn"
        if ly_do and ly_do != "Vượt trần khách sạn":
            duyet = 0
        cho = (tien or 0) - duyet
        tong_dong += tien or 0
        chi_tiet.append([ma, ten, loai or d["loai"], d["dien_giai"], tien,
                         d["ct"], duyet, cho, ly_do])
        if ly_do:
            van_de.append([ma, ten, loai or d["loai"], tien, d["ct"], ly_do,
                           cho])
    lech = (doc_tien(dau["Cộng"]) or 0) - tong_dong
    if lech:
        van_de.append([ma, ten, "", lech, "", "Tổng trên phiếu lệch", None])
    ct_phieu = [c for c in chi_tiet if c[0] == ma]
    chi_duyet, cho = sum(c[6] for c in ct_phieu), sum(c[7] for c in ct_phieu)
    phu_cap = so_ngay * qd.PHU_CAP_NGAY
    tam_ung = doc_tien(dau["Tạm ứng (đồng)"]) or 0
    tong = phu_cap + chi_duyet
    bang.append([ma, dau["Mã NV"], ten, dau["Phòng ban"], dau["Nơi đến"],
                 so_ngay, phu_cap, chi_duyet, tong, tam_ung,
                 max(tong - tam_ung, 0), max(tam_ung - tong, 0), cho])

# ---------------------------------------------------------------- bảng
COT = ["Mã phiếu", "Mã NV", "Họ tên", "Phòng ban", "Nơi đến", "Số ngày",
       "Phụ cấp lưu trú", "Chi phí được duyệt", "Tổng được duyệt", "Tạm ứng",
       "Chi thêm", "Thu hồi tạm ứng", "Chờ xác nhận"]
bang = pd.DataFrame(bang, columns=COT)
chi_tiet = pd.DataFrame(chi_tiet, columns=[
    "Mã phiếu", "Họ tên", "Loại chi phí", "Diễn giải", "Số tiền đề nghị",
    "Số chứng từ", "Số tiền duyệt", "Chờ xác nhận", "Ghi chú"])
can_kt = pd.DataFrame(van_de, columns=[
    "Mã phiếu", "Họ tên", "Loại chi phí", "Số tiền", "Số chứng từ",
    "Vấn đề", "Chờ xác nhận"])
can_kt["Người xác nhận"] = ""
theo_phong = bang.groupby("Phòng ban").agg(**{
    "Số phiếu": ("Mã phiếu", "count"),
    "Phụ cấp lưu trú": ("Phụ cấp lưu trú", "sum"),
    "Chi phí được duyệt": ("Chi phí được duyệt", "sum"),
    "Tổng được duyệt": ("Tổng được duyệt", "sum"),
    "Tạm ứng": ("Tạm ứng", "sum"), "Chi thêm": ("Chi thêm", "sum"),
    "Thu hồi tạm ứng": ("Thu hồi tạm ứng", "sum"),
    "Chờ xác nhận": ("Chờ xác nhận", "sum")}).sort_values(
    "Tổng được duyệt", ascending=False)
theo_phong.loc["Tổng cộng"] = theo_phong.sum()
theo_phong = theo_phong.reset_index()
ghi_chu = pd.DataFrame({"Mục": [
    "Kỳ", "Phụ cấp lưu trú", "Chứng từ", "Trần khách sạn",
    "Chờ xác nhận", "Lưu ý"], "Nội dung": [
    qd.KY, f"{so(qd.PHU_CAP_NGAY)} đồng mỗi ngày công tác",
    f"Khoản từ {so(qd.NGUONG_CHUNG_TU)} đồng phải có số chứng từ",
    "Hà Nội, TP.HCM 1.000.000; Đà Nẵng 900.000; nơi khác 700.000 mỗi đêm",
    "Khoản chưa duyệt tự động, xem sheet Cần kiểm tra",
    "Quy định mẫu của công ty giả định, không phải tư vấn pháp lý"]})
ghi_excel(FILE_RA, {"Bảng thanh toán": bang, "Theo phòng ban": theo_phong,
                    "Chi tiết khoản chi": chi_tiet, "Cần kiểm tra": can_kt,
                    "Ghi chú": ghi_chu})

# ---------------------------------------------------------------- tóm tắt
de_nghi = int(chi_tiet["Số tiền đề nghị"].sum())
duyet = int(chi_tiet["Số tiền duyệt"].sum())
cho = int(chi_tiet["Chờ xác nhận"].sum())
assert de_nghi == duyet + cho                  # soát chéo tiền khoản chi
print("Làm sạch trước khi tính:")
print(f"  Ngày gõ thành chữ, đã đổi thành ngày : {dem['ngay_chu']} phiếu")
print(f"  Số tiền gõ thành chữ, đã đổi thành số: {dem['tien_chu']} dòng")
print(f"  Tên loại viết lệch, đã chuẩn hóa     : {dem['loai_lech']} dòng")
print(f"Phiếu vào bảng thanh toán: {len(bang)}/{len(doc)}"
      f" (loại {len(loai_phieu)} phiếu ngày sai)")
print(f"Khoản chi đề nghị {so(de_nghi)} = duyệt {so(duyet)}"
      f" + chờ {so(cho)} đồng")
print(f"Phụ cấp lưu trú      : {so(int(bang['Phụ cấp lưu trú'].sum()))} đồng")
print(f"Tổng được duyệt      : {so(int(bang['Tổng được duyệt'].sum()))} đồng")
print(f"Tạm ứng đã nhận      : {so(int(bang['Tạm ứng'].sum()))} đồng")
print(f"Chi thêm cho {int((bang['Chi thêm'] > 0).sum()):>2} phiếu : "
      f"{so(int(bang['Chi thêm'].sum()))} đồng")
print(f"Thu hồi từ   {int((bang['Thu hồi tạm ứng'] > 0).sum()):>2} phiếu : "
      f"{so(int(bang['Thu hồi tạm ứng'].sum()))} đồng")
print(f"Cần kiểm tra: {len(can_kt)} dòng")
for ten, n in can_kt["Vấn đề"].value_counts().items():
    print(f"  {ten:<26}{n}")
print(f"Đã ghi {FILE_RA} (5 sheet)")
