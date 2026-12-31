"""Đóng gói hồ sơ theo từng khách hàng thành file ZIP.
Chạy:  python dong_goi.py            (đóng gói thật)
       python dong_goi.py --chay-thu (chỉ in kế hoạch, không tạo ZIP)"""
import hashlib
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd

from cau_hinh import (BO_QUA, BO_QUA_DAU, COT_EMAIL, COT_MA, COT_TEN,
                      DANH_SACH, GIOI_HAN_MB, KY, MAU_MA, MUC_NEN, NHOM,
                      NHOM_KHAC, THU_MUC_GOC, THU_MUC_RA)


def bo_dau(chu):
    """'Công ty Đông Hải' -> 'Cong-ty-Dong-Hai' (an toàn cho tên tệp)."""
    chu = chu.replace("đ", "d").replace("Đ", "D")
    chu = unicodedata.normalize("NFD", chu)
    chu = "".join(c for c in chu if unicodedata.category(c) != "Mn")
    return re.sub(r"[^A-Za-z0-9]+", "-", chu).strip("-")


def tim_ma(ten_tep):
    """Lấy mã khách hàng ở đầu tên tệp, trả về dạng chuẩn KH003 hoặc None."""
    m = re.match(MAU_MA, ten_tep, flags=re.IGNORECASE)
    return f"KH{m.group(1)}" if m else None


def xep_nhom(ten_tep):
    """Chọn thư mục con bên trong ZIP theo từ khóa trong tên tệp."""
    thap = ten_tep.lower()
    for nhom, tu_khoa in NHOM:
        if any(k in thap for k in tu_khoa):
            return nhom
    return NHOM_KHAC


def ma_bam(duong_dan):
    """Mã băm SHA-256 của nội dung tệp: hai tệp giống hệt nhau thì trùng mã."""
    return hashlib.sha256(Path(duong_dan).read_bytes()).hexdigest()


def doc_danh_sach():
    ds = pd.read_excel(DANH_SACH, dtype=str)
    ds[COT_MA] = ds[COT_MA].str.strip().str.upper()
    if ds[COT_MA].duplicated().any():
        sys.exit(f"Lỗi: mã trùng trong {DANH_SACH}: "
                 f"{sorted(ds[COT_MA][ds[COT_MA].duplicated()])}")
    return ds.set_index(COT_MA)


def quet_thu_muc(ds):
    """Gán từng tệp cho một khách hàng; tệp không gán được thì để riêng."""
    theo_khach, can_xem, bo_qua = {}, [], 0
    for p in sorted(Path(THU_MUC_GOC).rglob("*")):
        if not p.is_file():
            continue
        if p.name in BO_QUA or p.name.startswith(BO_QUA_DAU):
            bo_qua += 1
            continue
        ma = tim_ma(p.name)
        if ma is None:
            can_xem.append((p.name, "Tên tệp không có mã khách hàng"))
        elif ma not in ds.index:
            can_xem.append((p.name, f"Mã {ma} không có trong danh sách"))
        else:
            theo_khach.setdefault(ma, []).append(p)
    return theo_khach, can_xem, bo_qua


def bo_trung(cac_tep):
    """Giữ một bản cho mỗi nội dung; trả về (tệp giữ lại, tệp bị bỏ)."""
    da_thay, giu, bo = set(), [], []
    for p in sorted(cac_tep, key=lambda p: (len(p.name), p.name)):
        h = ma_bam(p)
        (bo if h in da_thay else giu).append(p)
        da_thay.add(h)
    giu.sort(key=lambda p: (xep_nhom(p.name), p.name))
    return giu, bo


def chia_phan(cac_tep):
    """Chia tệp thành nhiều phần, mỗi phần tổng dung lượng gốc ≤ giới hạn."""
    gioi_han = GIOI_HAN_MB * 1024 ** 2
    phan, hien_tai, co = [], [], 0
    for p in cac_tep:
        n = p.stat().st_size
        if hien_tai and co + n > gioi_han:
            phan.append(hien_tai)
            hien_tai, co = [], 0
        hien_tai.append(p)
        co += n
    return phan + [hien_tai]


def ghi_zip(duong_zip, cac_tep):
    """Ghi một file ZIP: tệp xếp vào thư mục con, kèm danh sách tệp."""
    dong = ["Thu muc,Ten tep,Dung luong (byte),SHA-256"]
    with zipfile.ZipFile(duong_zip, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=MUC_NEN) as z:
        for p in cac_tep:
            ten_trong_zip = f"{xep_nhom(p.name)}/{p.name}"
            z.write(p, arcname=ten_trong_zip)
            dong.append(f"{xep_nhom(p.name)},{p.name},{p.stat().st_size},"
                        f"{ma_bam(p)}")
        z.writestr("DANH_SACH_TEP.csv", "\n".join(dong) + "\n")


def mb(so_byte):
    return f"{so_byte / 1024 ** 2:.2f}".replace(".", ",")


def main(chay_thu=False):
    ds = doc_danh_sach()
    theo_khach, can_xem, bo_qua = quet_thu_muc(ds)
    tong_tep = sum(len(v) for v in theo_khach.values()) + len(can_xem)
    print(f"Danh sách: {len(ds)} khách hàng")
    print(f"Thư mục {THU_MUC_GOC}/: {tong_tep} tệp hồ sơ, "
          f"bỏ qua {bo_qua} tệp tạm/hệ thống")
    ra = Path(THU_MUC_RA)
    if not chay_thu:
        ra.mkdir(exist_ok=True)
        for cu in ra.glob("*.zip"):          # chạy lại: xóa ZIP cũ trước
            cu.unlink()
    bao_cao = []
    for ma, kh in ds.iterrows():
        if ma not in theo_khach:
            can_xem.append(("(không có tệp)", f"{ma}: chưa có hồ sơ nào"))
            continue
        giu, bo = bo_trung(theo_khach[ma])
        can_xem += [(p.name, f"Trùng nội dung, đã bỏ ({ma})") for p in bo]
        cac_phan = chia_phan(giu)
        for i, phan in enumerate(cac_phan, start=1):
            duoi = f"_phan{i}" if len(cac_phan) > 1 else ""
            ten_zip = f"{ma}_{bo_dau(kh[COT_TEN])}_{KY}{duoi}.zip"
            goc = sum(p.stat().st_size for p in phan)
            if chay_thu:
                print(f"  {ten_zip[:56]:<56} {len(phan):>2} tệp "
                      f"{mb(goc):>6} MB")
                continue
            ghi_zip(ra / ten_zip, phan)
            nen = (ra / ten_zip).stat().st_size
            bao_cao.append({"Mã KH": ma, "Tên khách hàng": kh[COT_TEN],
                            "Email nhận": kh[COT_EMAIL], "File ZIP": ten_zip,
                            "Số tệp": len(phan),
                            "MB gốc": round(goc / 2**20, 2),
                            "MB ZIP": round(nen / 2**20, 2),
                            "Giảm (%)": round(100 * (1 - nen / goc), 1)})
    if chay_thu:
        print(f"Chạy thử xong: chưa tạo file nào. Cần xem lại: {len(can_xem)}")
        return
    bc = pd.DataFrame(bao_cao)
    cx = pd.DataFrame(can_xem, columns=["Tệp", "Lý do"])
    bc.to_csv(ra / "bao_cao_dong_goi.csv", index=False)
    cx.to_csv(ra / "can_xem_lai.csv", index=False)
    with pd.ExcelWriter(ra / "bao_cao_dong_goi.xlsx") as w:
        bc.to_excel(w, sheet_name="Đã đóng gói", index=False)
        cx.to_excel(w, sheet_name="Cần xem lại", index=False)
    goc, nen = bc["MB gốc"].sum(), bc["MB ZIP"].sum()
    print(f"Đã tạo {len(bc)} file ZIP cho {bc['Mã KH'].nunique()} "
          f"khách hàng, gồm {bc['Số tệp'].sum()} tệp")
    print(f"Dung lượng: {goc:.2f} MB gốc -> {nen:.2f} MB ZIP".replace(".", ",")
          + f" (giảm {100 * (1 - nen / goc):.1f}%)".replace(".", ","))
    nhieu_phan = bc[bc["File ZIP"].str.contains("_phan")]
    for ma in nhieu_phan["Mã KH"].unique():
        print(f"  {ma} vượt {GIOI_HAN_MB} MB nên chia thành "
              f"{(nhieu_phan['Mã KH'] == ma).sum()} phần")
    print(f"Báo cáo: {THU_MUC_RA}/bao_cao_dong_goi.xlsx (2 sheet)")
    print(f"Cần xem lại: {len(cx)} mục (sheet 'Cần xem lại')")
    for ten, ly_do in can_xem:
        print(f"  - {ten[:40]:<40} {ly_do}")


if __name__ == "__main__":
    main(chay_thu="--chay-thu" in sys.argv)
