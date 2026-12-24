"""Tìm file trùng lặp theo NỘI DUNG, không theo tên.
  python tim_trung.py           -> chỉ XEM TRƯỚC, ghi bao_cao_trung.csv
  python tim_trung.py --chuyen  -> làm theo bao_cao_trung.csv đã soát:
                                   chuyển file thừa vào thùng chờ xóa"""
import csv
import filecmp
import hashlib
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

from cau_hinh import (BAO_CAO, BO_QUA_TIEN_TO, DAU_HIEU_BAN_SAO,
                      KICH_THUOC_DAU, NHAT_KY, THU_MUC_QUET, THUNG_CHO_XOA,
                      UU_TIEN)

BAN_SAO = re.compile(DAU_HIEU_BAN_SAO, re.IGNORECASE)


def mb(so_byte):
    return f"{so_byte / 1024 / 1024:.1f}".replace(".", ",") + " MB"


def liet_ke(goc: Path):
    ds, bo_qua = [], Counter()
    for f in sorted(goc.rglob("*")):
        phan = f.relative_to(goc).parts
        if f.is_symlink() or not f.is_file() or phan[0] == THUNG_CHO_XOA:
            continue
        if any(p.startswith(BO_QUA_TIEN_TO) for p in phan):
            bo_qua["ẩn hoặc khóa"] += 1
        elif f.stat().st_size == 0:
            bo_qua["rỗng"] += 1
        else:
            ds.append(f)
    return ds, bo_qua


def ma_bam(f: Path, chi_phan_dau=False) -> str:
    with open(f, "rb") as fh:
        if chi_phan_dau:
            return hashlib.sha256(fh.read(KICH_THUOC_DAU)).hexdigest()
        return hashlib.file_digest(fh, "sha256").hexdigest()


def gom_nhom(cac_nhom, khoa):
    """Chia mỗi nhóm theo khóa mới, chỉ giữ nhóm còn từ 2 file trở lên."""
    moi = []
    for nhom in cac_nhom:
        theo_khoa = defaultdict(list)
        for f in nhom:
            theo_khoa[khoa(f)].append(f)
        moi += [g for g in theo_khoa.values() if len(g) > 1]
    return moi


def tim_nhom_trung(ds):
    buoc = [("cùng dung lượng", lambda f: f.stat().st_size),
            (f"giống {KICH_THUOC_DAU // 1024} KB đầu",
             lambda f: ma_bam(f, chi_phan_dau=True)),
            ("giống mã SHA-256", ma_bam)]
    nhom = [ds]
    for ten, khoa in buoc:
        nhom = gom_nhom(nhom, khoa)
        print(f"  Lọc {ten:<20}{sum(map(len, nhom)):>5} file"
              f"{len(nhom):>5} nhóm")
    # Chốt chặn cuối: so từng byte với file đầu nhóm
    chac = [g for g in nhom
            if all(filecmp.cmp(g[0], f, shallow=False) for f in g[1:])]
    print(f"  So từng byte: {len(chac)}/{len(nhom)} nhóm khớp hoàn toàn")
    return chac


def thu_tu_giu(f: Path, goc: Path):
    """Khóa sắp xếp: nhỏ hơn = nên giữ hơn."""
    rel = f.relative_to(goc)
    return (rel.parts[0] not in UU_TIEN,       # nằm ngoài thư mục chính thức
            bool(BAN_SAO.search(f.stem)),      # tên có đuôi kiểu bản sao
            f.stat().st_mtime,                 # bản có sớm nhất
            len(rel.parts), str(rel))          # đường dẫn ngắn hơn


def lap_ke_hoach(nhom, goc: Path):
    ton_cho = lambda g: g[0].stat().st_size * (len(g) - 1)  # byte thừa
    dong = []
    for i, g in enumerate(sorted(nhom, key=ton_cho, reverse=True), start=1):
        g = sorted(g, key=lambda f: thu_tu_giu(f, goc))
        noi_giu = g[0].relative_to(goc).parts[0]
        for f in g:
            rel = f.relative_to(goc)
            if f == g[0]:
                viec = "GIỮ"
            elif noi_giu in UU_TIEN and rel.parts[0] in UU_TIEN \
                    and rel.parts[0] != noi_giu:
                viec = "CẦN XEM"               # 2 nơi chính thức: để người xem
            else:
                viec = "CHUYỂN"
            dong.append({"Nhóm": i, "Việc": viec, "File": rel.as_posix(),
                         "Byte": f.stat().st_size, "SHA-256": ma_bam(f)})
    return dong


def xem_truoc(goc: Path):
    ds, bo_qua = liet_ke(goc)
    tong = sum(f.stat().st_size for f in ds)
    print(f"Quét {goc}/: {len(ds)} file, {mb(tong)}")
    print("  Bỏ qua: " + " · ".join(f"{v} file {k}" for k, v in bo_qua.items()))
    nhom = tim_nhom_trung(ds)
    dong = lap_ke_hoach(nhom, goc)
    with open(BAO_CAO, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(dong[0]) if dong else ["Nhóm"])
        w.writeheader()
        w.writerows(dong)
    dem = Counter(d["Việc"] for d in dong)
    thua = [d for d in dong if d["Việc"] == "CHUYỂN"]
    print(f"Kết quả: {len(nhom)} nhóm trùng · giữ {dem['GIỮ']} · "
          f"chuyển {dem['CHUYỂN']} · cần xem {dem['CẦN XEM']}")
    print(f"  Lấy lại được {mb(sum(d['Byte'] for d in thua))} / {mb(tong)}")
    noi = Counter(d["File"].split("/")[0] for d in thua)
    ds_noi = [f"{k} {v}" for k, v in noi.most_common()]
    for i in range(0, len(ds_noi), 3):        # 3 thư mục mỗi dòng
        nhan = "File thừa nằm ở:" if i == 0 else ""
        print(f"  {nhan:<17}" + " · ".join(ds_noi[i:i + 3]))
    for d in [d for d in dong if d["Việc"] == "GIỮ"][:3]:
        g = [x for x in dong if x["Nhóm"] == d["Nhóm"]]
        print(f"  Nhóm {d['Nhóm']}: {len(g)} bản, thừa "
              f"{mb(d['Byte'] * (len(g) - 1))}\n    giữ {d['File']}")
    print("XEM TRƯỚC: chưa chuyển, chưa xóa file nào.")
    print(f"Soát {BAO_CAO} (muốn giữ thì sửa Việc thành GIỮ),")
    print("rồi chạy lại với --chuyen.")


def kiem_tra_lai(d, giu: dict, goc: Path):
    """Trả về lý do KHÔNG được chuyển, hoặc None nếu vẫn an toàn."""
    f, k = goc / d["File"], giu.get(d["Nhóm"])
    if not f.exists():
        return "file thừa không còn ở chỗ cũ"
    if ma_bam(f) != d["SHA-256"]:
        return "file thừa đã bị sửa sau khi xem trước"
    if k is None or not k.exists():
        return "không còn file GIỮ của nhóm này"
    if not filecmp.cmp(f, k, shallow=False):
        return "nội dung đã khác file GIỮ"
    return None


def chuyen(goc: Path):
    if not Path(BAO_CAO).exists():
        sys.exit(f"Chưa có {BAO_CAO}: hãy chạy xem trước và soát đã.")
    with open(BAO_CAO, encoding="utf-8-sig") as fh:   # Excel lưu có BOM
        dong = list(csv.DictReader(fh))
    giu = {d["Nhóm"]: goc / d["File"] for d in dong if d["Việc"] == "GIỮ"}
    can_chuyen = [d for d in dong if d["Việc"] == "CHUYỂN"]
    thung_goc = goc / THUNG_CHO_XOA
    nk = thung_goc / NHAT_KY
    moi = not nk.exists()
    lan_cu = [int(p.name[4:]) for p in thung_goc.glob("lan_*")]
    if not moi:
        with open(nk, encoding="utf-8") as fh:
            lan_cu += [int(d["lan"]) for d in csv.DictReader(fh)]
    lan = 1 + max(lan_cu, default=0)           # số lần chạy không bao giờ lặp
    thung = thung_goc / f"lan_{lan}"
    thung.mkdir(parents=True)
    da_chuyen, so_byte, bo_qua = 0, 0, []
    with open(nk, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if moi:
            w.writerow(["lan", "tu", "den", "giu_lai", "sha256"])
        for d in can_chuyen:
            if ly_do := kiem_tra_lai(d, giu, goc):
                bo_qua.append((d["File"], ly_do))
                continue
            dich = thung / d["File"]           # giữ nguyên đường dẫn con
            dich.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.move(goc / d["File"], dich)
            except OSError as e:               # ví dụ: file đang mở
                bo_qua.append((d["File"], f"không chuyển được: {e.strerror}"))
                continue
            w.writerow([lan, d["File"], dich.relative_to(goc).as_posix(),
                        giu[d["Nhóm"]].relative_to(goc).as_posix(),
                        d["SHA-256"]])
            fh.flush()                         # dừng giữa chừng vẫn khôi phục
            da_chuyen += 1
            so_byte += int(d["Byte"])
    print(f"Làm theo {BAO_CAO}: {len(can_chuyen)} file đánh dấu CHUYỂN")
    print(f"  Đã chuyển {da_chuyen} file ({mb(so_byte)}) vào "
          f"{THUNG_CHO_XOA}/lan_{lan}/")
    print(f"  Bỏ qua {len(bo_qua)} file vì không còn chắc chắn an toàn:")
    for ten, ly_do in bo_qua:
        print(f"    {ten}\n      -> {ly_do}")
    ds, _ = liet_ke(goc)
    print(f"Ngoài thùng còn {len(ds)} file, "
          f"{mb(sum(f.stat().st_size for f in ds))}")
    print(f"Chưa xóa hẳn file nào. Nhật ký: {THUNG_CHO_XOA}/{NHAT_KY}")


def main():
    tham_so = [a for a in sys.argv[1:] if not a.startswith("--")]
    goc = Path(tham_so[0] if tham_so else THU_MUC_QUET).expanduser()
    if not goc.is_dir():
        sys.exit(f"Không thấy thư mục: {goc}")
    if "--chuyen" in sys.argv:
        chuyen(goc)
    else:
        xem_truoc(goc)


if __name__ == "__main__":
    main()
