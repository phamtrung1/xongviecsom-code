"""Chấm điểm từng việc lặp lại: tốn bao nhiêu giờ mỗi tháng, có tự động được
không, và bao lâu thì thời gian tiết kiệm bù lại thời gian viết script.
Cách chạy: python cham_diem.py [file_nhat_ky.csv]"""
import sys

import pandas as pd

import tieu_chi as tc


def doc_du_lieu(file_nhat_ky):
    nk = pd.read_csv(file_nhat_ky, dtype=str).fillna("")
    dd = pd.read_csv(tc.DAC_DIEM, dtype={"Giờ viết script": float})
    loi = []
    phut = pd.to_numeric(nk["Số phút"], errors="coerce")
    for i in nk.index[phut.isna() | (phut <= 0)]:
        loi.append(f"dòng {i + 2}: Số phút = '{nk.at[i, 'Số phút']}'"
                   " (cần ghi số nguyên, ví dụ 45)")
    la = sorted(set(nk["Công việc"]) - set(dd["Công việc"]))
    for ten in la:
        n = (nk["Công việc"] == ten).sum()
        loi.append(f"'{ten}' ({n} dòng) chưa có trong file đặc điểm việc")
    if loi:
        print(f"DỪNG: {file_nhat_ky} có {len(loi)} vấn đề, chưa chấm điểm.")
        for x in loi:
            print("  -", x)
        print("Sửa nhật ký, hoặc thêm việc mới vào", tc.DAC_DIEM)
        sys.exit(1)
    nk["Số phút"] = phut.astype(int)
    nk["Ngoại lệ"] = nk["Ngoại lệ"] == "có"
    return nk, dd


def tong_hop(nk):
    return nk.groupby("Công việc").agg(
        so_lan=("Số phút", "size"),
        phut_tb=("Số phút", "mean"),
        gio_thang=("Số phút", lambda s: s.sum() / 60),
        so_nguoi=("Nhân viên", "nunique"),
        ngoai_le=("Ngoại lệ", "mean"),
    ).reset_index()


def phan_loai(r):
    if r["Cần phán đoán"] == "có":
        return "Giữ làm tay"
    if r["Đầu vào có cấu trúc"] == "không" or r["Quy tắc rõ"] == "không":
        return "Chuẩn hóa trước"
    if r["Ổn định 6 tháng"] == "không":
        return "Chờ ổn định"
    if r["gio_tiet_kiem"] <= 0:
        return "Không đáng"
    if r["hoan_von"] <= tc.LAM_NGAY:
        return "Làm ngay"
    if r["hoan_von"] <= tc.XEP_HANG:
        return "Xếp hàng"
    return "Chưa đáng"


def cham_diem(nk, dd, nhan_gio_viet=1.0):
    bang = tong_hop(nk).merge(dd, on="Công việc", how="left")
    bang["gio_viet"] = bang["Giờ viết script"] * nhan_gio_viet
    # Script chỉ lo phần không có ngoại lệ, và vẫn phải soát lại kết quả
    bang["gio_tiet_kiem"] = (bang["gio_thang"] * (1 - bang["ngoai_le"])
                             * (1 - tc.TY_LE_SOAT_LAI) - tc.GIO_BAO_TRI_THANG)
    bang["hoan_von"] = bang["gio_viet"] / bang["gio_tiet_kiem"]
    bang["ket_luan"] = bang.apply(phan_loai, axis=1)
    bang["thu_tu"] = bang["ket_luan"].map(tc.THU_TU.index)
    return bang.sort_values(["thu_tu", "hoan_von"]).reset_index(drop=True)


def so(x, le=1):
    return f"{x:.{le}f}".replace(".", ",")


if __name__ == "__main__":
    file_nk = sys.argv[1] if len(sys.argv) > 1 else tc.NHAT_KY
    nk, dd = doc_du_lieu(file_nk)
    print(f"Đọc {len(nk)} dòng nhật ký, {nk['Công việc'].nunique()} đầu việc,"
          f" {nk['Nhân viên'].nunique()} người")
    print(f"Tổng thời gian làm việc lặp lại: {so(nk['Số phút'].sum() / 60)}"
          f" giờ / 4 tuần")
    bang = cham_diem(nk, dd)
    print(f"{'Công việc':<31}{'Giờ/th':>7}{'N.lệ':>6}{'Hoàn vốn':>10}"
          f"  Kết luận")
    for _, r in bang.iterrows():
        hv = (f"{so(r['hoan_von'])} th" if r["gio_tiet_kiem"] > 0
              and r["ket_luan"] in tc.THU_TU[:3] else "–")
        print(f"{r['Công việc']:<31}{so(r['gio_thang']):>7}"
              f"{r['ngoai_le']:>6.0%}{hv:>10}  {r['ket_luan']}")
    r = bang.iloc[0]
    print(f"Cách tính, việc đầu bảng: {so(r['gio_thang'])} giờ x "
          f"{1 - r['ngoai_le']:.0%} x {1 - tc.TY_LE_SOAT_LAI:.0%} - "
          f"{so(tc.GIO_BAO_TRI_THANG)} = {so(r['gio_tiet_kiem'])} giờ/tháng")
    print(f"  hoàn vốn = {so(r['gio_viet'], 0)} giờ viết / "
          f"{so(r['gio_tiet_kiem'])} = {so(r['hoan_von'])} tháng")
    dem = bang["ket_luan"].value_counts()
    kl = [f"{k} {dem[k]}" for k in tc.THU_TU if k in dem]
    print("Kết luận:", ", ".join(kl[:4]))
    print("         ", ", ".join(kl[4:]))
    lam = bang[bang["ket_luan"] == "Làm ngay"]
    print(f"Nhóm Làm ngay: {len(lam)} việc, tiết kiệm "
          f"{so(lam['gio_tiet_kiem'].sum())} giờ/tháng, cần "
          f"{so(lam['gio_viet'].sum(), 0)} giờ viết script")
    bang.to_csv("xep_hang.csv", index=False)
    print("Đã ghi xep_hang.csv")
