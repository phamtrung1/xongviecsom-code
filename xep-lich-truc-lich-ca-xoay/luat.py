"""Đọc dữ liệu, lịch tháng, giờ nghỉ giữa hai ca và hàm soát luật dùng chung."""
import calendar
import csv
from datetime import date, datetime, timedelta

from quy_dinh import (CA, CAN_CUOI_TUAN, CAN_NGAY_THUONG, NAM, NGAY_LE,
                      NGHI_GIUA_HAI_CA, THANG, TOI_DA_NGAY_LIEN_TIEP)

THU = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]


def doc_du_lieu(file_nv, file_nghi):
    with open(file_nv, encoding="utf-8") as f:
        nv = {r["Mã NV"]: r for r in csv.DictReader(f)}
    nghi = {}
    with open(file_nghi, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ngay = datetime.strptime(r["Ngày nghỉ"], "%d/%m/%Y").date()
            if r["Mã NV"] not in nv:
                raise SystemExit(f"Mã NV lạ trong file nghỉ: {r['Mã NV']}")
            nghi[(r["Mã NV"], ngay)] = r["Lý do"]
    return nv, nghi


def cac_ngay():
    so_ngay = calendar.monthrange(NAM, THANG)[1]
    return [date(NAM, THANG, d) for d in range(1, so_ngay + 1)]


def loai_ngay(ngay):
    if ngay in NGAY_LE:
        return "lễ"
    return "cuối tuần" if ngay.weekday() >= 5 else "thường"


def nhu_cau(ngay):
    return CAN_NGAY_THUONG if loai_ngay(ngay) == "thường" else CAN_CUOI_TUAN


def phut(hhmm):
    return int(hhmm[:2]) * 60 + int(hhmm[3:])


def gio_nghi(ca_truoc, ca_sau):
    """Số giờ nghỉ khi làm ca_truoc hôm nay rồi ca_sau ngày mai."""
    _, bd1, kt1 = CA[ca_truoc]
    ket_thuc = phut(kt1) + (1440 if phut(kt1) <= phut(bd1) else 0)
    bat_dau_mai = phut(CA[ca_sau][1]) + 1440
    return (bat_dau_mai - ket_thuc) / 60


CAP_CAM = {(a, b) for a in CA for b in CA if gio_nghi(a, b) < NGHI_GIUA_HAI_CA}


def kiem_tra(lich, nv, nghi):
    """lich: {(mã NV, ngày): mã ca}. Trả về {tên luật: [mô tả vi phạm]}."""
    loi = {"Thiếu người": [], "Nghỉ giữa ca dưới 12 giờ": [],
           "Xếp vào ngày đã xin nghỉ": [], "Ca đêm cho người không làm đêm": [],
           f"Làm quá {TOI_DA_NGAY_LIEN_TIEP} ngày liền": []}
    ngays = cac_ngay()
    for ngay in ngays:
        for ca, can in nhu_cau(ngay).items():
            co = sum(1 for m in nv if lich.get((m, ngay)) == ca)
            if co < can:
                loi["Thiếu người"].append(f"{ngay:%d/%m} ca {ca}: {co}/{can}")
    for m in nv:
        lien_tiep = 0
        for ngay in ngays:
            ca = lich.get((m, ngay))
            mai = lich.get((m, ngay + timedelta(days=1)))
            if ca and mai and (ca, mai) in CAP_CAM:
                loi["Nghỉ giữa ca dưới 12 giờ"].append(
                    f"{m} {ngay:%d/%m} {ca} → {mai}")
            if ca and (m, ngay) in nghi:
                loi["Xếp vào ngày đã xin nghỉ"].append(f"{m} {ngay:%d/%m}")
            if ca == "Đ" and nv[m]["Làm ca đêm"] == "Không":
                loi["Ca đêm cho người không làm đêm"].append(f"{m} {ngay:%d/%m}")
            lien_tiep = lien_tiep + 1 if ca else 0
            if lien_tiep == TOI_DA_NGAY_LIEN_TIEP + 1:
                loi[f"Làm quá {TOI_DA_NGAY_LIEN_TIEP} ngày liền"].append(
                    f"{m} đến {ngay:%d/%m}")
    return loi


def thong_ke(lich, nv):
    """Mỗi người: tổng ca, ca sáng/chiều/đêm, ca cuối tuần, ca ngày lễ."""
    tk = {m: {"Tổng": 0, "S": 0, "C": 0, "Đ": 0, "Cuối tuần": 0, "Lễ": 0}
          for m in nv}
    for (m, ngay), ca in lich.items():
        tk[m]["Tổng"] += 1
        tk[m][ca] += 1
        tk[m]["Cuối tuần"] += loai_ngay(ngay) == "cuối tuần"
        tk[m]["Lễ"] += loai_ngay(ngay) == "lễ"
    return tk


def chenh_lech(tk, nv, cot):
    """Người nhiều nhất trừ người ít nhất; ca đêm chỉ xét người làm đêm."""
    ds = [m for m in nv if cot != "Đ" or nv[m]["Làm ca đêm"] == "Có"]
    gia_tri = [tk[m][cot] for m in ds]
    return min(gia_tri), max(gia_tri)
