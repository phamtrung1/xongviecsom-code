"""Gộp ảnh chụp, ảnh scan thành 1 file PDF khổ A4 cho từng thư mục hồ sơ.

Cách dùng:  python gop_ho_so.py [thư mục ảnh]      (mặc định: ho_so_scan)
"""
import csv
import io
import re
import sys
from pathlib import Path

from fpdf import FPDF
from PIL import Image, ImageOps

# ---- Cấu hình: sửa ở đây cho hợp với công việc của bạn ----
THU_MUC_PDF = Path("pdf_ho_so")
DUOI_ANH = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"}
FILE_HE_THONG = {"thumbs.db", "desktop.ini"}
CANH_DAI_TOI_DA = 2000       # pixel; khoảng 180 dpi khi in khổ A4
CHAT_LUONG_JPEG = 80         # 1–95: càng cao càng nét, file càng nặng
LE = 10                      # lề trang, mm
HAU_TO_LOI = "_CAN-KIEM-TRA"
FONT = Path(__file__).parent / "fonts" / "BeVietnamPro-Regular.ttf"


def khoa_tu_nhien(p):
    """So phần số theo giá trị: scan_2 đứng trước scan_10."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.name.lower())]


def mb(so_byte):
    return f"{so_byte / 1_048_576:.1f}".replace(".", ",")


def chuan_hoa(duong_dan):
    """Mở 1 ảnh: xoay theo EXIF, bỏ nền trong suốt, thu nhỏ, nén lại thành JPEG."""
    with Image.open(duong_dan) as goc:
        goc.load()                               # ảnh hỏng sẽ báo lỗi ngay ở đây
        da_xoay = goc.getexif().get(274, 1) != 1     # 274 = thẻ Orientation
        im = ImageOps.exif_transpose(goc)
    trong_suot = im.mode in ("RGBA", "LA") or "transparency" in im.info
    if trong_suot:                               # dán lên nền trắng
        im = im.convert("RGBA")
        nen = Image.new("RGB", im.size, "white")
        nen.paste(im, mask=im.getchannel("A"))
        im = nen
    else:                                        # ảnh xám giữ xám cho nhẹ
        im = im.convert("L" if im.mode in ("1", "L") else "RGB")
    im.thumbnail((CANH_DAI_TOI_DA, CANH_DAI_TOI_DA))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=CHAT_LUONG_JPEG)
    return buf, im.size, da_xoay, trong_suot


def ghi_pdf(ten, cac_trang, dich):
    """Mỗi ảnh một trang A4 (dọc hoặc ngang theo ảnh), căn giữa, có chân trang."""
    pdf = FPDF(unit="mm", format="A4")
    pdf.set_auto_page_break(False)
    pdf.add_font("BVP", "", str(FONT))
    pdf.set_title(ten)
    for i, (p, buf, (w, h)) in enumerate(cac_trang, 1):
        pdf.add_page(orientation="L" if w > h else "P")
        vung_w, vung_h = pdf.w - 2 * LE, pdf.h - 2 * LE - 6   # 6 mm chân trang
        ty_le = min(vung_w / w, vung_h / h)
        rw, rh = w * ty_le, h * ty_le
        pdf.image(buf, x=(pdf.w - rw) / 2, y=LE + (vung_h - rh) / 2, w=rw, h=rh)
        pdf.set_font("BVP", size=8)
        pdf.set_xy(LE, pdf.h - LE - 4)
        pdf.cell(text=f"{ten} · trang {i}/{len(cac_trang)} · {p.name}")
    pdf.output(str(dich))


def gop_mot_ho_so(thu_muc):
    """Gộp 1 thư mục, trả về 1 dòng nhật ký."""
    tat_ca = [p for p in thu_muc.iterdir() if p.is_file()
              and not p.name.startswith(".") and p.name.lower() not in FILE_HE_THONG]
    anh = sorted((p for p in tat_ca if p.suffix.lower() in DUOI_ANH),
                 key=khoa_tu_nhien)
    dong = {"Hồ sơ": thu_muc.name, "Số ảnh": len(anh), "Số trang": 0,
            "Ảnh gốc (MB)": mb(sum(p.stat().st_size for p in anh)),
            "PDF (MB)": "", "Kết quả": "", "Ghi chú": ""}
    bo_qua = [p.name for p in tat_ca if p not in anh]
    dich = THU_MUC_PDF / f"{thu_muc.name}.pdf"
    dich_loi = THU_MUC_PDF / f"{thu_muc.name}{HAU_TO_LOI}.pdf"
    if not anh:
        dong["Kết quả"] = "Không có ảnh"
        return dong
    moi_nhat = max([p.stat().st_mtime for p in tat_ca] + [thu_muc.stat().st_mtime])
    if dich.exists() and dich.stat().st_mtime >= moi_nhat:
        dong.update({"Số trang": len(anh), "PDF (MB)": mb(dich.stat().st_size),
                     "Kết quả": "Đã có, bỏ qua"})
        return dong

    cac_trang, loi, so_xoay, so_trong_suot = [], [], 0, 0
    for p in anh:
        try:
            buf, kich_thuoc, da_xoay, trong_suot = chuan_hoa(p)
        except (OSError, SyntaxError, ValueError):
            loi.append(p.name)                   # ghi lại, không dừng cả lô
            continue
        cac_trang.append((p, buf, kich_thuoc))
        so_xoay += da_xoay
        so_trong_suot += trong_suot

    ra, cu = (dich_loi, dich) if loi else (dich, dich_loi)
    if cac_trang:
        ghi_pdf(thu_muc.name, cac_trang, ra)
    xoa_cu = cu.exists()
    cu.unlink(missing_ok=True)                   # xóa bản cũ không còn đúng
    ghi_chu = [f"xoay theo EXIF {so_xoay} ảnh" if so_xoay else "",
               f"xóa bản cũ {cu.name}" if xoa_cu else "",
               f"bỏ nền trong suốt {so_trong_suot} ảnh" if so_trong_suot else "",
               f"bỏ qua: {', '.join(bo_qua)}" if bo_qua else "",
               f"ẢNH LỖI: {', '.join(loi)}" if loi else ""]
    pdf_byte = ra.stat().st_size if cac_trang else 0
    dong.update({"Số trang": len(cac_trang),
                 "PDF (MB)": mb(pdf_byte) if cac_trang else "",
                 "Kết quả": "Cần kiểm tra" if loi else "Đủ trang",
                 "Ghi chú": "; ".join(x for x in ghi_chu if x),
                 "_goc": sum(p.stat().st_size for p in anh), "_pdf": pdf_byte,
                 "_xoay": so_xoay, "_trong_suot": so_trong_suot})
    return dong


def main():
    goc = Path(sys.argv[1] if len(sys.argv) > 1 else "ho_so_scan")
    if not goc.is_dir():
        sys.exit(f"Không thấy thư mục '{goc}'.\n"
                 "Kiểm tra lại tên thư mục ảnh; tên có dấu cách thì đặt "
                 "trong ngoặc kép.")
    THU_MUC_PDF.mkdir(exist_ok=True)
    cac_thu_muc = sorted((d for d in goc.iterdir() if d.is_dir()), key=khoa_tu_nhien)
    nhat_ky = []
    print(f"Gộp ảnh trong {goc}/ -> {THU_MUC_PDF}/")
    for d in cac_thu_muc:
        r = gop_mot_ho_so(d)
        nhat_ky.append(r)
        if r["Kết quả"] in ("Đủ trang", "Cần kiểm tra"):
            print(f"  {r['Hồ sơ']:<28}{r['Số ảnh']:>3} ảnh ->{r['Số trang']:>3} trang"
                  f"{r['Ảnh gốc (MB)']:>7} -> {r['PDF (MB)']:>4} MB")
        else:
            print(f"  {r['Hồ sơ']:<28}{r['Kết quả']}")
        for x in r["Ghi chú"].split("; "):
            if x.startswith(("ẢNH LỖI", "bỏ qua", "xóa")):
                print(f"      ! {x}")

    with open("nhat_ky_gop.csv", "w", newline="", encoding="utf-8-sig") as f:
        cot = [k for k in nhat_ky[0] if not k.startswith("_")]
        w = csv.DictWriter(f, fieldnames=cot, extrasaction="ignore")
        w.writeheader()
        w.writerows(nhat_ky)

    dem = lambda kq: sum(r["Kết quả"] == kq for r in nhat_ky)
    moi = [r for r in nhat_ky if r["Kết quả"] in ("Đủ trang", "Cần kiểm tra")]
    tong = lambda k: sum(r[k] for r in moi)
    print(f"Tổng: {len(nhat_ky)} thư mục · gộp mới {len(moi)} · "
          f"bỏ qua vì PDF đã có {dem('Đã có, bỏ qua')} · "
          f"không có ảnh {dem('Không có ảnh')}")
    if moi:
        print(f"  Đủ trang {dem('Đủ trang')} · cần kiểm tra {dem('Cần kiểm tra')}"
              f" · tổng {tong('Số trang')} trang")
        print(f"  Đã xoay theo EXIF {tong('_xoay')} ảnh · "
              f"bỏ nền trong suốt {tong('_trong_suot')} ảnh")
        print(f"  Ảnh gốc {mb(tong('_goc'))} MB -> PDF {mb(tong('_pdf'))} MB "
              f"(bằng {tong('_pdf') / tong('_goc'):.0%} dung lượng gốc)")
    print("Nhật ký: nhat_ky_gop.csv")


if __name__ == "__main__":
    main()
