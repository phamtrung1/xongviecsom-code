"""Báo cáo đơn hàng mỗi sáng, viết để giao cho lịch chạy tự động.

Chạy tay:            python bao_cao_sang.py
Chạy thử giờ khác:   python bao_cao_sang.py --luc "02/12/2026 07:30"
"""
import argparse
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

# Mọi đường dẫn tính từ thư mục chứa script, không phụ thuộc nơi bắt đầu chạy
GOC = Path(__file__).resolve().parent
HOP_THU = GOC / "hop_thu"            # phần mềm bán hàng xuất file vào đây
DA_XU_LY = GOC / "da_xu_ly"          # làm xong thì chuyển file sang đây
BAO_CAO = GOC / "bao_cao"
TONG_HOP = BAO_CAO / "tong_hop_ngay.csv"
NHAT_KY = GOC / "nhat_ky.txt"
COT_CAN_CO = ["Mã đơn", "Ngày", "Kênh", "Thành tiền"]
NGAY_BAN_HANG = {0, 1, 2, 3, 4, 5}   # thứ Hai đến thứ Bảy (thứ Hai = 0)
LUC_CHAY = datetime.now()


def ghi(muc, noi_dung):
    """Chạy theo lịch thì không ai nhìn màn hình: ghi mọi việc ra file."""
    dong = f"{LUC_CHAY:%d/%m %H:%M} [{muc}] {noi_dung}"
    print(dong)
    with open(NHAT_KY, "a", encoding="utf-8") as f:
        f.write(dong + "\n")


def ngay_cua(p):
    return datetime.strptime(p.stem[-10:], "%Y-%m-%d").date()


def file_bao_cao(ngay):
    return BAO_CAO / f"bao_cao_{ngay:%Y-%m-%d}.xlsx"


def lam_bao_cao(p):
    ngay = ngay_cua(p)
    df = pd.read_csv(p, encoding="utf-8-sig", dtype={"Mã đơn": str})
    thieu = [c for c in COT_CAN_CO if c not in df.columns]
    if thieu:
        raise ValueError("thiếu cột " + ", ".join(thieu))
    ngay_dong = pd.to_datetime(df["Ngày"], format="%d/%m/%Y").dt.date
    if (ngay_dong != ngay).any():
        raise ValueError("có dòng không thuộc ngày của file")
    tom_tat = (df.groupby("Kênh")
                 .agg(**{"Số đơn": ("Mã đơn", "count"),
                         "Doanh thu": ("Thành tiền", "sum")})
                 .sort_values("Doanh thu", ascending=False).reset_index())
    with pd.ExcelWriter(file_bao_cao(ngay)) as w:
        tom_tat.to_excel(w, sheet_name="Tóm tắt", index=False)
        df.to_excel(w, sheet_name="Đơn hàng", index=False)
    doanh_thu = int(df["Thành tiền"].sum())
    pd.DataFrame([{"Ngày": f"{ngay:%d/%m/%Y}", "Số đơn": len(df),
                   "Doanh thu": doanh_thu,
                   "Tạo lúc": f"{LUC_CHAY:%d/%m/%Y %H:%M}"}]).to_csv(
        TONG_HOP, mode="a", header=not TONG_HOP.exists(), index=False,
        encoding="utf-8")
    return len(df), doanh_thu


def main():
    global LUC_CHAY
    ap = argparse.ArgumentParser()
    ap.add_argument("--luc", help="giả lập giờ chạy dd/mm/yyyy HH:MM")
    tham_so = ap.parse_args()
    if tham_so.luc:
        LUC_CHAY = datetime.strptime(tham_so.luc, "%d/%m/%Y %H:%M")
    for thu_muc in (HOP_THU, DA_XU_LY, BAO_CAO):
        thu_muc.mkdir(exist_ok=True)

    co_van_de = False
    cac_file = sorted(HOP_THU.glob("don_hang_*.csv"))
    ghi("BẮT ĐẦU", f"{len(cac_file)} file trong hộp thư")
    for p in cac_file:
        ngay = ngay_cua(p)
        if file_bao_cao(ngay).exists():          # chạy lại: không làm hai lần
            ghi("BỎ QUA", f"ngày {ngay:%d/%m} đã có báo cáo")
            shutil.move(p, DA_XU_LY / p.name)
            continue
        try:
            so_don, doanh_thu = lam_bao_cao(p)
        except Exception as loi:                 # file hỏng: ghi lại, làm tiếp
            co_van_de = True
            ghi("LỖI", f"{p.name}: {loi}")
            continue
        shutil.move(p, DA_XU_LY / p.name)
        tien = f"{doanh_thu:,}".replace(",", ".")
        ghi("XONG", f"ngày {ngay:%d/%m}: {so_don} đơn, {tien} đồng")

    hom_qua = LUC_CHAY.date() - timedelta(days=1)
    if (hom_qua.weekday() in NGAY_BAN_HANG
            and not file_bao_cao(hom_qua).exists()
            and not (HOP_THU / f"don_hang_{hom_qua:%Y-%m-%d}.csv").exists()):
        co_van_de = True
        ghi("CẢNH BÁO", f"chưa có file ngày {hom_qua:%d/%m}")
    ma_thoat = 1 if co_van_de else 0
    ghi("KẾT THÚC", f"mã thoát {ma_thoat}")
    sys.exit(ma_thoat)


if __name__ == "__main__":
    try:
        main()
    except Exception as loi:                     # lỗi không lường trước
        ghi("LỖI NẶNG", repr(loi))
        sys.exit(2)
