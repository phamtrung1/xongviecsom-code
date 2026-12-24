"""Vì sao không thể tìm file trùng theo tên, theo dung lượng hay chỉ phần đầu?
Lấy 4 cặp file thật trong ổ mẫu và so sánh từng tiêu chí."""
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

from cau_hinh import THU_MUC_QUET
from tim_trung import ma_bam

GOC = Path(THU_MUC_QUET)


def tom_tat(ten, a: Path, b: Path):
    cung_co = a.stat().st_size == b.stat().st_size
    cung_dau = ma_bam(a, chi_phan_dau=True) == ma_bam(b, chi_phan_dau=True)
    ha, hb = ma_bam(a), ma_bam(b)
    co = lambda x: "giống" if x else "khác"
    print(f"{ten}")
    print(f"  {a.relative_to(GOC)}")
    print(f"  {b.relative_to(GOC)}")
    print(f"  tên: {co(a.name == b.name)} · dung lượng: {co(cung_co)} · "
          f"4 KB đầu: {co(cung_dau)} · SHA-256: {co(ha == hb)}")
    print(f"  SHA-256: {ha[:12]}… / {hb[:12]}…")


# 1) Cùng tên, khác nội dung
tom_tat("1) Cùng tên, KHÁC nội dung:",
        GOC / "Bao_cao_thang/Bao cao thang 10.xlsx",
        GOC / "Email_dinh_kem/Bao cao thang 10.xlsx")

# 2) Khác tên, cùng nội dung: ảnh Zalo đã bị đổi tên
zalo = sorted((GOC / "Zalo_nhan").glob("z*.jpg"))[0]
goc_anh = next(f for f in sorted((GOC / "Anh_chung_tu").glob("*.jpg"))
               if ma_bam(f) == ma_bam(zalo))
tom_tat("2) Khác tên, CÙNG nội dung:", goc_anh, zalo)

# 3) Hai hợp đồng in từ một mẫu: cùng dung lượng, giống 4 KB đầu
theo_co = defaultdict(list)
for f in sorted((GOC / "Hop_dong").glob("*.pdf")):
    theo_co[f.stat().st_size].append(f)
a, b = next(g for g in theo_co.values() if len(g) == 2)
tom_tat("3) Cùng mẫu hợp đồng, khác người:", a, b)

# 4) Bảng kê lưu 2 lần: dữ liệu trong ô giống hệt, nhưng byte khác
x = GOC / "Bao_cao_thang/Bang ke T11.xlsx"
y = GOC / "Email_dinh_kem/Bang ke T11.xlsx"
o = lambda f: [r for r in load_workbook(f).active.iter_rows(values_only=True)]
tom_tat("4) Bảng kê lưu 2 lần:", x, y)
print(f"  Dữ liệu trong ô: {'giống hệt' if o(x) == o(y) else 'khác'} "
      f"({len(o(x))} dòng) -> script KHÔNG coi là trùng")
