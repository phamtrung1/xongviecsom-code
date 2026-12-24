"""Sắp xếp thư mục Downloads theo loại file và tháng.
Mặc định chỉ XEM TRƯỚC. Thêm --thuc-hien thì mới chuyển file thật.
Cách chạy:  python sap_xep.py [thư mục] [--thuc-hien]"""
import csv
import hashlib
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from cau_hinh import (DANG_TAI_DO, DINH_DANG_THANG, LOAI_FILE, LOAI_KHAC,
                      NHAT_KY, TEN_HE_THONG, THU_MUC_DICH, THU_MUC_TRUNG,
                      TIEN_TO_BO_QUA)

DUOI_SANG_LOAI = {d: loai for loai, ds in LOAI_FILE.items() for d in ds}


def ly_do_bo_qua(f: Path) -> str | None:
    if any(f.name.startswith(t) for t in TIEN_TO_BO_QUA):
        return "file ẩn hoặc file khóa"
    if f.name.lower() in TEN_HE_THONG:
        return "file hệ thống"
    if f.suffix.lower() in DANG_TAI_DO:
        return "đang tải dở"
    return None


def ma_noi_dung(f: Path) -> str:  # "vân tay" SHA-256 của nội dung file
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for khoi in iter(lambda: fh.read(1 << 20), b""):
            h.update(khoi)
    return h.hexdigest()


def ten_chua_dung(dich: Path, da_dung: set) -> Path:
    goc, n = dich, 2
    while dich.exists() or dich in da_dung:  # không bao giờ ghi đè
        dich = goc.with_name(f"{goc.stem} ({n}){goc.suffix}")
        n += 1
    return dich


def lap_ke_hoach(thu_muc: Path):
    dich_goc = thu_muc / THU_MUC_DICH
    da_co = {}  # mã nội dung -> file đã sắp xếp (kể cả từ lần chạy trước)
    if dich_goc.exists():
        da_co = {ma_noi_dung(f): f for f in dich_goc.rglob("*")
                 if f.is_file() and f.name != NHAT_KY}
    files = sorted((f for f in thu_muc.iterdir() if f.is_file()),
                   key=lambda f: (f.stat().st_mtime, f.name))
    ke_hoach, bo_qua, da_dung = [], Counter(), set()
    for f in files:
        if ly_do := ly_do_bo_qua(f):
            bo_qua[ly_do] += 1
            continue
        ma = ma_noi_dung(f)
        thang = datetime.fromtimestamp(f.stat().st_mtime).strftime(
            DINH_DANG_THANG)
        if ma in da_co:  # trùng nội dung: tách riêng, không xóa
            loai, ghi_chu = THU_MUC_TRUNG, f"trùng với {da_co[ma].name}"
            dich = dich_goc / THU_MUC_TRUNG / f.name
        else:
            loai, ghi_chu = DUOI_SANG_LOAI.get(f.suffix.lower(), LOAI_KHAC), ""
            dich = dich_goc / loai / thang / f.name
        moi = ten_chua_dung(dich, da_dung)
        if moi != dich:
            ghi_chu = f"trùng tên, lưu thành {moi.name}"
        da_dung.add(moi)
        da_co.setdefault(ma, moi)
        ke_hoach.append(dict(file=f, dich=moi, loai=loai, thang=thang,
                             ma=ma, ghi_chu=ghi_chu))
    return ke_hoach, bo_qua


def ghi_ke_hoach(ke_hoach, thu_muc: Path):
    with open("ke_hoach.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["File hiện tại", "Chuyển tới", "Ghi chú"])
        for k in ke_hoach:
            dich = k["dich"].relative_to(thu_muc / THU_MUC_DICH).parent
            w.writerow([k["file"].name, f"{dich}/", k["ghi_chu"]])


def in_tom_tat(ke_hoach, bo_qua, thu_muc: Path):
    so_tm = sum(p.is_dir() and p.name != THU_MUC_DICH for p in thu_muc.iterdir())
    print(f"Thư mục: {thu_muc}/ · thư mục con giữ nguyên: {so_tm}")
    print(f"Bỏ qua {sum(bo_qua.values())} file: " + " · ".join(
        f"{k} {v}" for k, v in sorted(bo_qua.items())))
    print(f"Kế hoạch cho {len(ke_hoach)} file:")
    dem = Counter(k["loai"] for k in ke_hoach)
    thang = {}
    for k in ke_hoach:
        thang.setdefault(k["loai"], set()).add(k["thang"])
    for loai in [*LOAI_FILE, LOAI_KHAC, THU_MUC_TRUNG]:
        if dem[loai]:
            ghi = ("không xóa, để bạn xem lại" if loai == THU_MUC_TRUNG
                   else f"{len(thang[loai])} tháng")
            print(f"  {loai:<20}{dem[loai]:>4} file   {ghi}")
    if not ke_hoach:
        print("  (không có file mới cần sắp xếp)")
    if len(ke_hoach) <= 8:  # ít file thì in từng file cho dễ soát
        for k in ke_hoach:
            dich = k["dich"].relative_to(thu_muc / THU_MUC_DICH).parent
            print(f"  {k['file'].name} -> {dich}/")
            if k["ghi_chu"]:
                print(f"      ({k['ghi_chu']})")


def thuc_hien(ke_hoach, thu_muc: Path):
    nk = thu_muc / THU_MUC_DICH / NHAT_KY
    lan = 1
    if nk.exists():
        with open(nk, encoding="utf-8") as fh:
            lan += max((int(d["lan"]) for d in csv.DictReader(fh)), default=0)
    nk.parent.mkdir(parents=True, exist_ok=True)
    moi_file = not nk.exists()
    da_chuyen, loi = 0, []
    with open(nk, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if moi_file:
            w.writerow(["lan", "tu", "den", "sha256"])
        for k in ke_hoach:
            try:
                k["dich"].parent.mkdir(parents=True, exist_ok=True)
                shutil.move(k["file"], k["dich"])
            except OSError as e:  # ví dụ: file đang mở trên Windows
                loi.append(f"{k['file'].name}: {e}")
                continue
            w.writerow([lan, k["file"].relative_to(thu_muc),
                        k["dich"].relative_to(thu_muc), k["ma"]])
            fh.flush()  # ghi ngay, lỡ dừng giữa chừng vẫn hoàn tác được
            da_chuyen += 1
    print(f"Lần chạy {lan}: đã chuyển {da_chuyen}/{len(ke_hoach)} file, "
          f"lỗi {len(loi)}")
    for x in loi:
        print("  LỖI", x)
    con = [p for p in thu_muc.iterdir() if p.is_file()]
    print(f"Ngoài cùng còn {len(con)} file, trong đó "
          f"{sum(ly_do_bo_qua(p) is not None for p in con)} file được bỏ qua")
    print(f"Nhật ký để hoàn tác: {nk.relative_to(thu_muc)}")


def main():
    tham_so = [a for a in sys.argv[1:] if not a.startswith("--")]
    thu_muc = Path(tham_so[0] if tham_so else "Downloads_mau").expanduser()
    if not thu_muc.is_dir():
        sys.exit(f"Không thấy thư mục: {thu_muc}")
    ke_hoach, bo_qua = lap_ke_hoach(thu_muc)
    in_tom_tat(ke_hoach, bo_qua, thu_muc)
    ghi_ke_hoach(ke_hoach, thu_muc)
    if "--thuc-hien" not in sys.argv:
        print("XEM TRƯỚC: chưa chuyển file nào. Đã ghi ke_hoach.csv.")
        print("Soát xong, chạy lại với --thuc-hien để chuyển thật.")
        return
    thuc_hien(ke_hoach, thu_muc)


if __name__ == "__main__":
    main()
