"""Các hàm đọc bảng công việc và xếp lịch dự án theo ngày làm việc."""
import re
from datetime import date

import numpy as np
import pandas as pd

NGAY_GOC = date(2026, 11, 2)         # ngày bắt đầu dự án (thứ Hai)
NGAY_BAO_CAO = date(2026, 11, 20)    # "hôm nay" của báo cáo (thứ Sáu)
MAU = {"xong": "1E6B52", "ke_hoach": "8FD0B5", "tre": "D9534F",
       "cuoi_tuan": "E4E9E6", "hom_nay": "F2B01E"}
COT = ["Mã", "Công việc", "Người phụ trách", "Số ngày", "Làm sau việc",
       "Bắt đầu cố định", "% xong"]


class LoiDuAn(Exception):
    """Bảng công việc có lỗi: nội dung là danh sách lỗi, mỗi lỗi một dòng."""


def chuan_ma(o):
    """' t 07 ' -> 'T07'."""
    return re.sub(r"\s+", "", str(o)).upper()


def doc_ma_truoc(o):
    """'T07; t05' -> ['T07', 'T05']. Ô trống -> []."""
    if pd.isna(o):
        return []
    return [chuan_ma(m) for m in re.split(r"[,;]", str(o)) if m.strip()]


def doc_so_ngay(o):
    """8, 8.0, '8 ngày' -> 8. Không đọc được thì báo lỗi, không đoán."""
    if isinstance(o, (int, float, np.number)) and not pd.isna(o):
        gia_tri = o
    else:
        so = re.fullmatch(r"\s*(\d+)\s*(ngày)?\s*", str(o), re.IGNORECASE)
        if not so:
            raise ValueError(f"số ngày '{o}' không đọc được")
        gia_tri = int(so.group(1))
    if gia_tri < 1 or gia_tri != int(gia_tri):
        raise ValueError(f"số ngày '{o}' phải là số nguyên từ 1 trở lên")
    return int(gia_tri)


def doc_phan_tram(o):
    """60, '60%', '60 %' -> 60. Ô trống -> 0. Chỉ nhận 0 đến 100."""
    if pd.isna(o):
        return 0.0
    if isinstance(o, (int, float, np.number)):
        gia_tri = float(o)
    else:
        sach = str(o).replace("%", "").replace(",", ".").strip()
        try:
            gia_tri = float(sach)
        except ValueError:
            raise ValueError(f"% xong '{o}' không đọc được") from None
    if not 0 <= gia_tri <= 100:
        raise ValueError(f"% xong '{o}' nằm ngoài khoảng 0 đến 100")
    return gia_tri


def doc_bang(duong_dan):
    """Đọc bảng công việc, chuẩn hóa từng ô, gom MỌI lỗi rồi mới báo."""
    tho = pd.read_excel(duong_dan)
    thieu = [c for c in COT if c not in tho.columns]
    if thieu:
        raise LoiDuAn(f"Thiếu cột: {', '.join(thieu)}\n"
                      f"Cột đang có: {', '.join(map(str, tho.columns))}")
    tho = tho.dropna(how="all")
    loi, dong = [], []
    for i, r in tho.iterrows():
        so_dong = i + 2                       # dòng 1 là dòng tên cột
        if pd.isna(r["Mã"]):
            loi.append(f"Dòng {so_dong}: thiếu mã việc")
            continue
        gia_tri = {}
        for khoa, ham in [("so_ngay", doc_so_ngay), ("xong", doc_phan_tram)]:
            cot = "Số ngày" if khoa == "so_ngay" else "% xong"
            try:
                gia_tri[khoa] = ham(r[cot])
            except ValueError as e:           # ghi lỗi, đọc tiếp các ô khác
                loi.append(f"Dòng {so_dong}: {e}")
                gia_tri[khoa] = None
        dong.append({
            "ma": chuan_ma(r["Mã"]), "viec": str(r["Công việc"]).strip(),
            "nguoi": str(r["Người phụ trách"]).strip(),
            "truoc": doc_ma_truoc(r["Làm sau việc"]),
            "co_dinh": r["Bắt đầu cố định"], "dong": so_dong, **gia_tri})
    bang = pd.DataFrame(dong)
    biet = set(bang["ma"])
    for ma, nhom in bang.groupby("ma"):
        if len(nhom) > 1:
            loi.append(f"Mã {ma} bị trùng ở các dòng "
                       f"{', '.join(map(str, nhom['dong']))}")
    for _, r in bang.iterrows():
        for t in r["truoc"]:
            if t not in biet:
                loi.append(f"Dòng {r['dong']} ({r['ma']}): việc làm "
                           f"trước '{t}' không có trong bảng")
            elif t == r["ma"]:
                loi.append(f"Dòng {r['dong']} ({r['ma']}): "
                           f"tự đứng sau chính nó")
    if loi:
        raise LoiDuAn("\n".join(loi))
    return bang


def ngay_lam_viec(goc, k):
    """Ngày làm việc thứ k (tính từ 0) kể từ ngày gốc, bỏ thứ Bảy, Chủ nhật."""
    return pd.Timestamp(np.busday_offset(np.datetime64(goc), int(k),
                                         roll="forward"))


def xep_lich(bang, ngay_goc=NGAY_GOC):
    """Tính ngày bắt đầu, kết thúc, độ dự trữ và đường găng cho từng việc."""
    truoc = dict(zip(bang["ma"], bang["truoc"]))
    so_ngay = dict(zip(bang["ma"], bang["so_ngay"]))
    # Xếp thứ tự: việc nào làm sau việc nào
    thu_tu, con = [], dict(truoc)
    while con:
        san_sang = [m for m, ds in con.items()
                    if all(t not in con for t in ds)]
        if not san_sang:
            raise LoiDuAn("Vòng lặp phụ thuộc giữa các việc: "
                          + ", ".join(con))
        for m in san_sang:
            thu_tu.append(m)
            del con[m]
    # Lượt đi: sớm nhất có thể bắt đầu (đếm theo ngày làm việc từ ngày gốc)
    goc = np.datetime64(ngay_goc)
    co_dinh = dict(zip(bang["ma"], bang["co_dinh"]))
    som = {}
    for m in thu_tu:
        moc = [som[t] + so_ngay[t] for t in truoc[m]]
        if not pd.isna(co_dinh[m]):
            moc.append(int(np.busday_count(goc, np.datetime64(
                pd.Timestamp(co_dinh[m]).date()))))
        som[m] = max(moc + [0])
    het = max(som[m] + so_ngay[m] for m in som)
    # Lượt về: muộn nhất có thể bắt đầu mà vẫn kịp ngày kết thúc dự án
    sau = {m: [k for k in truoc if m in truoc[k]] for m in truoc}
    muon = {}
    for m in reversed(thu_tu):
        han = min((muon[k] for k in sau[m]), default=het)
        muon[m] = han - so_ngay[m]
    kq = bang.copy()
    kq["bd"] = [ngay_lam_viec(ngay_goc, som[m]) for m in kq["ma"]]
    kq["kt"] = [ngay_lam_viec(ngay_goc, som[m] + so_ngay[m] - 1)
                for m in kq["ma"]]
    kq["du_tru"] = [muon[m] - som[m] for m in kq["ma"]]
    kq["gang"] = kq["du_tru"] == 0
    return kq


def trang_thai(r, hom_nay=NGAY_BAO_CAO):
    """Xong / Trễ hạn / Đang làm / Quá ngày bắt đầu / Chưa đến."""
    hom_nay = pd.Timestamp(hom_nay)
    if r["xong"] >= 100:
        return "Xong"
    if r["kt"] < hom_nay:
        return "Trễ hạn"
    if r["bd"] <= hom_nay:
        return "Đang làm" if r["xong"] > 0 else "Quá ngày bắt đầu"
    return "Chưa đến"
