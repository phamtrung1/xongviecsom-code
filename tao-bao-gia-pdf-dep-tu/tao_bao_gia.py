"""Tạo hàng loạt báo giá PDF từ bảng giá và file yêu cầu báo giá.

Chạy: python tao_bao_gia.py [file_bang_gia.xlsx]
"""
import sys
import time
from pathlib import Path

from openpyxl import Workbook

from cau_hinh import COT_YEU_CAU
from doc_du_lieu import dinh_dang, doc_bang, doc_bang_gia, gom_bao_gia
from mau_bao_gia import BaoGiaPDF, ve_bao_gia

file_gia = sys.argv[1] if len(sys.argv) > 1 else "bang_gia.xlsx"
bat_dau = time.perf_counter()
bang_gia, gia_dang_chu = doc_bang_gia(file_gia)
yeu_cau = doc_bang("yeu_cau_bao_gia.xlsx", COT_YEU_CAU)
hop_le, giu_lai, ma_da_sua = gom_bao_gia(yeu_cau, bang_gia)

thu_muc = Path("bao_gia_pdf")
thu_muc.mkdir(exist_ok=True)
for bg in hop_le:                          # mỗi báo giá một file PDF
    pdf = BaoGiaPDF(bg["so"])
    ve_bao_gia(pdf, bg)
    pdf.output(str(thu_muc / f"{bg['so']}.pdf"))
    bg["so_trang"] = pdf.page_no()
thoi_gian = time.perf_counter() - bat_dau

so = Workbook()                            # sổ theo dõi báo giá
ws = so.active
ws.title = "Sổ báo giá"
ws.append(["Mã báo giá", "Ngày", "Khách hàng", "Số món", "Số trang",
           "Tạm tính", "Chiết khấu", "Phí giao", "Tổng cộng", "Trạng thái"])
for bg in hop_le:
    ws.append([bg["so"], bg["ngay"], bg["khach"], len(bg["dong"]),
               bg["so_trang"], bg["tam_tinh"], bg["chiet_khau"],
               bg["phi_giao"], bg["tong"], "Đã tạo PDF"])
for so_bg, loi in giu_lai:
    ws.append([so_bg, None, None, None, None, None, None, None, None,
               "Giữ lại: " + "; ".join(loi)])
so.save("so_bao_gia.xlsx")

print(f"Bảng giá: {len(bang_gia)} sản phẩm "
      f"({gia_dang_chu} giá lưu dạng chữ đã đổi sang số)")
print(f"Yêu cầu: {len(hop_le) + len(giu_lai)} báo giá, {len(yeu_cau)} dòng "
      f"({ma_da_sua} mã hàng được chuẩn hóa)")
for bg in hop_le:
    ck = f"giảm {bg['pct']}%" if bg["pct"] else "không giảm"
    giao = (f"giao {dinh_dang(bg['phi_giao'])}" if bg["phi_giao"]
            else "miễn phí giao")
    print(f"  {bg['so']}  {len(bg['dong']):>2} món  {bg['so_trang']} trang  "
          f"{ck:<10} {giao:<13} {dinh_dang(bg['tong']):>12} đ")
for so_bg, loi in giu_lai:
    print(f"  Giữ lại {so_bg}: {'; '.join(loi)}")
print(f"Đã tạo {len(hop_le)} báo giá PDF trong thư mục {thu_muc}/")
print(f"Tổng giá trị {len(hop_le)} báo giá: "
      f"{dinh_dang(sum(bg['tong'] for bg in hop_le))} đồng")
giay = f"{thoi_gian:.2f}".replace(".", ",")
print(f"Thời gian chạy: {giay} giây"
      + (" (dưới 1 giây)" if thoi_gian < 1 else ""))
print("Đã ghi sổ theo dõi: so_bao_gia.xlsx")
