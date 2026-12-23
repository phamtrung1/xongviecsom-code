"""Tạo thẻ nhân viên hàng loạt: danh sách Excel + thư mục ảnh
-> mỗi người một file PNG, một file PDF A4 để in, một file Excel báo cáo."""
import re
import sys
from pathlib import Path

import pandas as pd
from fpdf import FPDF
from PIL import Image

import cau_hinh as ch
from chuan_hoa import chuan_hoa_ma, chuan_hoa_ten, danh_muc_anh
from ve_the import CO_TEN, ve_the

# 1) Đọc danh sách, kiểm tra đủ cột
file = sys.argv[1] if len(sys.argv) > 1 else ch.FILE_DANH_SACH
df = pd.read_excel(file, dtype=str)
thieu = [c for c in ch.COT.values() if c not in df.columns]
if thieu:
    print(f"LỖI: {file} thiếu cột: {', '.join(thieu)}")
    print(f"  Các cột đang có: {', '.join(df.columns)}")
    print("  Sửa tên cột trong Excel hoặc trong cau_hinh.py rồi chạy lại.")
    sys.exit(1)
df = df.rename(columns={v: k for k, v in ch.COT.items()})
df["dong"] = df.index + 2                         # số dòng trong Excel
print(f"Đọc {file}: {len(df)} dòng")

# 2) Chuẩn hóa mã NV và họ tên
ma_moi, ten_moi = df["ma"].map(chuan_hoa_ma), df["ten"].map(chuan_hoa_ten)
print(f"Chuẩn hóa: sửa {(ma_moi != df['ma']).sum()} mã NV, "
      f"{(ten_moi != df['ten']).sum()} họ tên")
df["ma_goc"], df["ten_goc"] = df["ma"], df["ten"]
df["ma"], df["ho_ten"] = ma_moi, ten_moi

# 3) Kiểm tra từng dòng: dòng nào có lỗi thì không in, ghi lại lý do
anh = danh_muc_anh(ch.THU_MUC_ANH)
trung = df["ma"].duplicated(keep=False)
xem_lai = []                                      # (dòng, mã, tên, vấn đề, in?)
hop_le = []
for i, r in df.iterrows():
    if not re.fullmatch(ch.MAU_MA_NV, r["ma"]):
        loi = f"Mã NV sai mẫu: '{r['ma_goc']}'"
    elif trung[i]:
        loi = "Trùng mã NV với dòng khác"
    elif r["ma"] not in anh:
        loi = "Không tìm thấy ảnh"
    else:
        hop_le.append(r)
        continue
    xem_lai.append((r["dong"], r["ma"], r["ho_ten"], loi, "Không"))
thua = sorted(set(anh) - set(df["ma"]))
for ma in thua:
    xem_lai.append(("", ma, "", f"Ảnh thừa: {anh[ma].name}", "Không"))

# 4) Vẽ thẻ PNG cho từng người hợp lệ
Path("the_png").mkdir(exist_ok=True)
da_tao, thu_nho = [], 0
for r in hop_le:
    goc = Image.open(anh[r["ma"]])
    w, h = goc.size
    the, co, vua = ve_the(r, goc)
    the.save(f"the_png/{r['ma']}.png", dpi=(ch.DPI, ch.DPI))
    da_tao.append((r["dong"], r["ma"], r["ho_ten"], r["bo_phan"],
                   anh[r["ma"]].name, f"{w}x{h}", co))
    thu_nho += co < CO_TEN
    canh_bao = []
    if w < ch.ANH_TOI_THIEU[0] or h < ch.ANH_TOI_THIEU[1]:
        canh_bao.append(f"Ảnh nhỏ {w}x{h} px, in sẽ mờ")
    if w > h:
        canh_bao.append("Ảnh chụp ngang, đã cắt giữa")
    if not vua:
        canh_bao.append("Họ tên quá dài, cần viết tắt")
    for c in canh_bao:
        xem_lai.append((r["dong"], r["ma"], r["ho_ten"], c, "Có"))
print(f"Đã vẽ {len(da_tao)} thẻ PNG ({ch.DPI} dpi), "
      f"{thu_nho} thẻ tự thu nhỏ chữ họ tên")

# 5) Ghép lên trang A4: 9 thẻ một trang, có viền xám để cắt
pdf = FPDF(format="A4")
pdf.set_auto_page_break(False)
pdf.add_font("BVP", "", "fonts/BeVietnamPro-Regular.ttf")
moi_trang = ch.COT_A4 * ch.HANG_A4
so_trang = -(-len(da_tao) // moi_trang)
le_x = (210 - ch.COT_A4 * ch.RONG_MM - (ch.COT_A4 - 1) * ch.KHE_MM) / 2
le_y = (297 - ch.HANG_A4 * ch.CAO_MM - (ch.HANG_A4 - 1) * ch.KHE_MM) / 2
for k, (_, ma, *_) in enumerate(da_tao):
    o = k % moi_trang
    if o == 0:
        pdf.add_page()
        pdf.set_font("BVP", "", 8)
        pdf.set_xy(le_x, 5)
        pdf.cell(0, 5, f"Trang {k // moi_trang + 1}/{so_trang} · in đúng "
                       "100%, không co giãn · cắt theo viền xám")
    x = le_x + (o % ch.COT_A4) * (ch.RONG_MM + ch.KHE_MM)
    y = le_y + (o // ch.COT_A4) * (ch.CAO_MM + ch.KHE_MM)
    pdf.image(f"the_png/{ma}.png", x=x, y=y, w=ch.RONG_MM, h=ch.CAO_MM)
    pdf.set_draw_color(150)
    pdf.set_line_width(0.2)
    pdf.rect(x, y, ch.RONG_MM, ch.CAO_MM)
pdf.output("the_nhan_vien_A4.pdf")
print(f"Đã ghép the_nhan_vien_A4.pdf: {so_trang} trang A4, "
      f"{moi_trang} thẻ mỗi trang")

# 6) Báo cáo Excel: thẻ đã tạo và các dòng cần xem lại
with pd.ExcelWriter("bao_cao_tao_the.xlsx") as ghi:
    pd.DataFrame(da_tao, columns=["Dòng Excel", "Mã NV", "Họ tên", "Bộ phận",
                                  "File ảnh", "Kích thước ảnh",
                                  "Cỡ chữ tên"]).to_excel(
        ghi, sheet_name="Đã tạo thẻ", index=False)
    pd.DataFrame(xem_lai, columns=["Dòng Excel", "Mã NV", "Họ tên", "Vấn đề",
                                   "Đã in thẻ?"]).to_excel(
        ghi, sheet_name="Cần xem lại", index=False)
chua_in = sum(1 for x in xem_lai if x[4] == "Không" and x[0] != "")
print(f"Kết quả: {len(da_tao)}/{len(df)} dòng có thẻ, {chua_in} dòng chưa in")
print(f"Cần xem lại ({len(xem_lai)} mục, ghi trong bao_cao_tao_the.xlsx):")
for dong, ma, ten, van_de, da_in in xem_lai:
    print(f"  {str(dong):>3} {ma:<7} {ten[:22]:<22} {van_de} [in: {da_in}]")
