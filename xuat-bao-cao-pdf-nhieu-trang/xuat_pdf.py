"""Từ file Excel vận đơn ra một báo cáo PDF nhiều trang có biểu đồ và bảng."""
import sys
from pathlib import Path

from bieu_do import cot_ngang, cot_theo_ngay
from cau_hinh import FILE_EXCEL, FILE_PDF, KHACH_HANG, KY, NGAY_LAP
from mau_bao_cao import BaoCao
from so_lieu import doc_du_lieu, pt, so, tinh_so_lieu

nguon = sys.argv[1] if len(sys.argv) > 1 else FILE_EXCEL
df, trung, sai_ngay = doc_du_lieu(nguon)
kpi, theo_tinh, theo_ngay, tre, hoan = tinh_so_lieu(df)

Path("bao_cao").mkdir(exist_ok=True)
cot_ngang(list(theo_tinh.index), list(theo_tinh["don"]),
          "bao_cao/bd_tinh.png", "Số vận đơn theo tỉnh, thành nhận")
cot_theo_ngay(theo_ngay, "bao_cao/bd_ngay.png", "Số vận đơn tạo mỗi ngày")

pdf = BaoCao()
# Trang 1: tổng quan
pdf.add_page()
pdf.set_font("BVP", "B", 20)
pdf.cell(0, 11, f"BÁO CÁO GIAO HÀNG {KY.upper()}", new_x="LMARGIN",
         new_y="NEXT")
pdf.set_font("BVP", "", 10)
pdf.cell(0, 6, f"Gửi: {KHACH_HANG}  ·  Ngày lập: {NGAY_LAP}",
         new_x="LMARGIN", new_y="NEXT")
pdf.ln(4)
pdf.tieu_de_muc("1. Tổng quan")
pdf.o_chi_so([(so(kpi["tong"]), "vận đơn trong kỳ"),
              (pt(kpi["thanh_cong"]), "giao thành công"),
              (pt(kpi["dung_han"]), "giao đúng hạn"),
              (so(kpi["cuoc"]), "tổng cước (đồng)")])
thap = theo_tinh["dung_han"].idxmin()
ngay_cao = theo_ngay["don"].idxmax()
pdf.set_font("BVP", "", 10)
for y in [f"Đã giao {so(kpi['giao'])} đơn, hoàn {kpi['hoan']} đơn, còn "
          f"{kpi['dang_giao']} đơn đang giao (chưa tính vào tỷ lệ).",
          f"Ngày {ngay_cao}/11 nhiều đơn nhất: {theo_ngay['don'].max()} đơn "
          f"(đợt khuyến mãi 11/11).",
          f"Tỷ lệ đúng hạn thấp nhất ở {thap}: "
          f"{pt(theo_tinh.loc[thap, 'dung_han'])}."]:
    pdf.multi_cell(0, 6, f"•  {y}", new_x="LMARGIN", new_y="NEXT")
pdf.ln(3)
pdf.image("bao_cao/bd_tinh.png", w=180)

# Trang 2: diễn biến theo ngày và bảng theo tỉnh
pdf.add_page()
pdf.tieu_de_muc("2. Diễn biến theo ngày")
pdf.image("bao_cao/bd_ngay.png", w=180)
pdf.ln(4)
pdf.tieu_de_muc("3. Kết quả theo tỉnh, thành")
dong = [[r.Index, so(r.don), r.hoan, pt(r.dung_han)]
        for r in theo_tinh.itertuples()]
dong.append(["Tổng cộng", so(kpi["tong"]), kpi["hoan"], pt(kpi["dung_han"])])
pdf.bang(["Tỉnh, thành", "Số đơn", "Hoàn", "Đúng hạn"], dong,
         (70, 35, 35, 40), ("LEFT", "RIGHT", "RIGHT", "RIGHT"))

# Phụ lục: danh sách chi tiết, tự trải ra nhiều trang
pdf.add_page()
pdf.tieu_de_muc(f"Phụ lục A. Đơn giao trễ hạn ({len(tre)} đơn)")
pdf.bang(["Mã vận đơn", "Tỉnh nhận", "Hạn giao", "Ngày giao", "Trễ"],
         [[r.ma, r.tinh, f"{r.han:%d/%m/%Y}", f"{r.ngay_giao:%d/%m/%Y}",
           f"{r.tre} ngày"] for r in tre.itertuples()],
         (36, 44, 34, 34, 32), ("LEFT", "LEFT", "CENTER", "CENTER", "RIGHT"))
pdf.tieu_de_muc(f"Phụ lục B. Đơn hoàn ({len(hoan)} đơn)")
pdf.bang(["Mã vận đơn", "Tỉnh nhận", "Lý do hoàn"],
         [[r.ma, r.tinh, r.ly_do] for r in hoan.itertuples()],
         (36, 44, 100), ("LEFT", "LEFT", "LEFT"))
pdf.tieu_de_muc("Phụ lục C. Dòng dữ liệu đã loại khỏi số liệu")
pdf.bang(["Mã vận đơn", "Lý do loại"],
         [[m, "Trùng mã vận đơn"] for m in trung["ma"]]
         + [[r.ma, f"Ngày giao {r.ngay_giao:%d/%m/%Y} trước ngày tạo"]
            for r in sai_ngay.itertuples()], (40, 140), ("LEFT", "LEFT"))
pdf.output(FILE_PDF)

print(f"Đọc {nguon}: {so(len(df) + len(trung) + len(sai_ngay))} dòng")
print(f"Loại {len(trung)} dòng trùng, tách {len(sai_ngay)} dòng sai ngày")
print(f"Đã ghi {FILE_PDF}")
print(f"  {pdf.pages_count} trang · 2 biểu đồ · 3 bảng phụ lục")
print(f"  Phụ lục A: {len(tre)} đơn trễ · Phụ lục B: {len(hoan)} đơn hoàn")
