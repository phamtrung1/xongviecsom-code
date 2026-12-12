"""Lọc hợp đồng lao động sắp hết hạn và xuất báo cáo nhắc hạn.

Chạy:  python nhac_han.py  [file.xlsx]  [--ngay dd/mm/yyyy]
"""
import sys
from datetime import date, datetime, timedelta

import pandas as pd

import quy_dinh as qd
from doc_ngay import doc_ngay, khong_dau, kieu_o, trong
from xuat_excel import ghi_bao_cao, ghi_thong_bao

XD, KXD = "Xác định thời hạn", "Không xác định thời hạn"


def doc_tham_so(args):
    chot = qd.NGAY_CHOT or date.today()
    if "--ngay" in args:
        i = args.index("--ngay")
        chot = datetime.strptime(args.pop(i + 1), "%d/%m/%Y").date()
        args.pop(i)
    return (args[0] if args else qd.TEP_MAC_DINH), chot


def chuan_hoa_loai(o):           # mọi cách ghi -> 2 loại chuẩn
    k = khong_dau(o)
    if "khong xac dinh" in k or "kxdth" in k:   # xét "không" TRƯỚC
        return KXD
    if "xac dinh" in k or "xdth" in k:
        return XD
    return None


# 1. ĐỌC FILE, KIỂM TRA CỘT, ĐỌC NGÀY
def doc_danh_sach(tep):
    bang = pd.read_excel(tep, dtype=object)
    thieu = [c for c in qd.COT if c not in bang.columns]
    if thieu:
        print(f"DỪNG: {tep} thiếu cột: {', '.join(thieu)}")
        co = list(map(str, bang.columns))
        print("  Cột đang có:", ", ".join(co[:4]) + ",")
        print("              ", ", ".join(co[4:]))
        print("  Cách sửa: đổi tên cột trong file, hoặc sửa bảng COT")
        print("  trong quy_dinh.py. Thiếu cột Trạng thái thì sẽ nhắc nhầm")
        print("  cả người đã nghỉ việc, nên script dừng, không đoán.")
        sys.exit(1)
    bang = bang[list(qd.COT)].rename(columns=qd.COT)
    bang["dong"] = bang.index + 2            # số dòng trong file Excel
    kieu = pd.concat([bang.bat_dau, bang.ket_thuc]).map(kieu_o)
    for c in ("bat_dau", "ket_thuc"):
        bang[c] = bang[c].map(doc_ngay).astype(object)
    bang["loai"] = bang.loai_goc.map(chuan_hoa_loai)
    bang["trang_thai"] = bang.trang_thai.astype(str).str.strip()
    return bang, kieu.value_counts()


def van_de(r):                   # một dòng có vấn đề gì? "" = không
    if trong(r.loai):
        return f"Loại HĐ không rõ: {r.loai_goc}"
    if trong(r.bat_dau):
        return "Không đọc được ngày bắt đầu"
    if r.loai == XD and trong(r.ket_thuc):
        return "HĐ xác định thời hạn nhưng trống ngày kết thúc"
    if not trong(r.ket_thuc) and r.ket_thuc < r.bat_dau:
        return "Ngày kết thúc trước ngày bắt đầu"
    if r.trang_thai not in (qd.DANG_LAM, qd.DA_NGHI):
        return f"Trạng thái không rõ: {r.trang_thai}"
    return ""


# 2. XẾP MỨC NHẮC
def xep_muc(con):
    if con < -qd.HAN_KY_MOI:
        return "Đã hết hạn quá 30 ngày"
    if con < 0:
        return "Đã hết hạn, chưa có HĐ mới"
    for den, ten in qd.MOC_NHAC:
        if con <= den:
            return ten
    return None


def ghi_chu(r):                  # lưu ý thêm cho người xử lý
    if r.lan >= 2:
        return "Đã ký 2 HĐ xác định thời hạn"
    return ""


def main():
    tep, chot = doc_tham_so(sys.argv[1:])
    den = chot + timedelta(qd.MOC_NHAC[-1][0])
    print(f"Ngày chốt {chot:%d/%m/%Y}: nhắc HĐ hết hạn đến {den:%d/%m/%Y}")
    bang, kieu = doc_danh_sach(tep)
    print(f"Đọc {tep}: {len(bang)} dòng, {bang.ma.nunique()} nhân viên")
    print("  Ô ngày: " + " · ".join(f"{k} {v}" for k, v in kieu.items()))
    print(f"  Loại HĐ: {bang.loai_goc.nunique()} cách ghi -> "
          f"{bang.loai.nunique()} loại chuẩn")

    bang["van_de"] = bang.apply(van_de, axis=1)
    loi = bang[bang.van_de != ""]
    sach = bang[~bang.ma.isin(loi.ma)]       # người có dòng lỗi: để riêng
    print(f"Cần kiểm tra dữ liệu: {loi.ma.nunique()} người, "
          "không đưa vào danh sách nhắc")

    # 3. MỖI NGƯỜI CHỈ LẤY HỢP ĐỒNG MỚI NHẤT
    so_lan = sach[sach.loai == XD].groupby("ma").size()
    moi = sach.sort_values(["ma", "bat_dau"]).groupby("ma").tail(1)
    dang_lam = moi[moi.trang_thai == qd.DANG_LAM]
    print(f"Lấy HĐ mới nhất: {len(sach)} dòng -> {len(moi)} người")
    print(f"  Đã nghỉ việc, bỏ qua: {len(moi) - len(dang_lam)} người")
    print(f"  Đã ký HĐ mới, chưa tới ngày hiệu lực: "
          f"{(dang_lam.bat_dau > chot).sum()} người")
    print(f"  HĐ không xác định thời hạn: "
          f"{(dang_lam.loai == KXD).sum()} người, không cần nhắc")

    xd = dang_lam[dang_lam.loai == XD].copy()
    xd["con"] = xd.ket_thuc.map(lambda d: (d - chot).days)
    xd["muc"] = xd.con.map(xep_muc)
    xd["lan"] = xd.ma.map(so_lan)
    nhac = xd[xd.muc.notna()].sort_values(["con", "ma"])
    nhac["ghi_chu"] = nhac.apply(ghi_chu, axis=1)
    print(f"DANH SÁCH NHẮC HẠN: {len(nhac)} người")
    for muc, so in nhac.muc.value_counts(sort=False).items():
        print(f"  {muc:<28}: {so} người")
    print(f"  Trong đó đã ký 2 HĐ xác định thời hạn: "
          f"{(nhac.lan >= 2).sum()} người")

    # Đối chứng: lọc thẳng trên mọi dòng, không lấy HĐ mới nhất
    tho = sach[sach.loai == XD]
    tho = tho[tho.ket_thuc <= den]
    print(f"Nếu lọc thẳng mọi dòng: {tho.ma.nunique()} người, "
          f"nhắc thừa {tho.ma.nunique() - len(nhac)} người")

    tep_bc = f"bao_cao_hop_dong_{chot:%Y-%m-%d}.xlsx"
    ghi_bao_cao(tep_bc, nhac, loi, chot, tep)
    so_tb = ghi_thong_bao(nhac, chot)
    print(f"Đã ghi {tep_bc} (4 sheet) và {so_tb} bản nháp thông báo")


if __name__ == "__main__":
    main()
