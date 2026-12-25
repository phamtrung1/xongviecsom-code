"""Mở lại mọi file kết quả bằng pypdf để kiểm tra, thay vì tin vào lời in ra."""
import csv
from pathlib import Path

from pypdf import PdfReader

from pdf_chung import chu_chuan, la_trang_ngang

ok = True


def bao(dieu_kien, cau):
    global ok
    ok = ok and dieu_kien
    print(f"  [{'OK' if dieu_kien else 'SAI'}] {cau}")


print("1) File gộp ho_so_thanh_toan_T11.pdf")
gop = PdfReader("ket_qua/ho_so_thanh_toan_T11.pdf")
muc_luc = gop.outline
with open("ket_qua/bao_cao_gop.csv", encoding="utf-8") as f:
    da_gop = [d for d in csv.DictReader(f) if d["Từ trang"] != "-"]
bao(len(muc_luc) == len(da_gop)
    and len(gop.pages) == sum(int(d["Số trang"]) for d in da_gop),
    f"{len(gop.pages)} trang, {len(muc_luc)} mục lục, khớp báo cáo gộp")
dau = gop.get_destination_page_number(muc_luc[0]) + 1
cuoi = gop.get_destination_page_number(muc_luc[-1]) + 1
print(f"       mục đầu: “{muc_luc[0].title}” -> trang {dau}")
print(f"       mục cuối: “{muc_luc[-1].title}” -> trang {cuoi}")
bao(gop.metadata.title == "Hồ sơ thanh toán tháng 11/2026",
    f"tiêu đề tài liệu: {gop.metadata.title}")

def dem_chieu_thuan(duong_dan):
    """Số trang có chữ "hồ sơ nhân sự" nằm thẳng khi mở ra xem.

    pypdf đo hướng chữ ngược chiều kim đồng hồ, còn cờ xoay của trang tính
    theo chiều kim đồng hồ: hai góc bằng nhau thì chữ hiện ra thẳng.
    """
    dem = 0
    for t in PdfReader(duong_dan).pages:
        chu = t.extract_text(orientations=(t.rotation % 360,))
        dem += "hồ sơ nhân sự" in chu_chuan(chu)
    return dem


print("2) Hồ sơ từng nhân viên (đã xoay và tách)")
scan = PdfReader("du_lieu/scan_ho_so_nhan_su.pdf")
print(f"       file scan gốc: {dem_chieu_thuan('du_lieu/scan_ho_so_nhan_su.pdf')}"
      f"/{len(scan.pages)} trang đọc được chiều thuận")
cac_file = sorted(Path("ket_qua/ho_so_nhan_vien").glob("*.pdf"))
tong = ngang = thuan = 0
for f in cac_file:
    r = PdfReader(f)
    tong += len(r.pages)
    ngang += sum(la_trang_ngang(t) for t in r.pages)
    thuan += dem_chieu_thuan(f)
bao(tong == len(scan.pages),
    f"{len(cac_file)} file, cộng lại {tong} trang = file scan {len(scan.pages)}")
bao(ngang == 0, f"trang còn nằm ngang: {ngang}")
bao(thuan == tong, f"trang đọc được chữ theo chiều thuận: {thuan}/{tong}")

print("3) File trích")
for f in sorted(Path("ket_qua").glob("trich_*.pdf")):
    print(f"       {f.name}: {len(PdfReader(f).pages)} trang")

print("KẾT LUẬN:", "tất cả khớp" if ok else "CÓ CHỖ SAI, xem lại")
