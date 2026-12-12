"""Tạo 1 file Excel sổ chi phí văn phòng (giả lập), mỗi tháng 1 sheet.

Công ty TNHH Thiết bị Sao Mai là tên giả định. Dữ liệu ngẫu nhiên với seed
cố định 2026 nên chạy lại vẫn ra đúng như vậy. Cố ý cài sẵn những lỗi hay
gặp khi nhiều người cùng nhập vào một file qua nhiều tháng.
"""
import random
from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from quy_tac import so_vn

rng = random.Random(2026)
THU_MUC = Path("du_lieu")
THU_MUC.mkdir(exist_ok=True)
FILE = THU_MUC / "chi_phi_2026.xlsx"

BO_PHAN = ["Hành chính", "Kinh doanh", "Kế toán", "Kho vận", "Kỹ thuật"]
NOI_DUNG = {  # nội dung chi -> (thấp nhất, cao nhất) nghìn đồng
    "Mua văn phòng phẩm": (150, 1800), "Mực in, giấy in": (300, 2500),
    "Nước uống, trà": (200, 900), "Cước điện thoại": (300, 1500),
    "Phí chuyển phát": (50, 600), "Sửa máy lạnh": (500, 3500),
    "Tiếp khách": (500, 4000), "Xăng xe công tác": (200, 1500),
    "Vé gửi xe": (100, 400), "Thay bóng đèn": (100, 700),
}
KIEU_COT = {  # (tên cột người nhập gõ, thông tin chứa trong cột)
    "A": [("Ngày", "ngay"), ("Số phiếu", "so_phieu"), ("Nội dung", "noi_dung"),
          ("Bộ phận", "bo_phan"), ("Số tiền (đ)", "so_tien")],
    "B": [("Ngày CT", "ngay"), ("Số CT", "so_phieu"), ("Diễn giải", "noi_dung"),
          ("Phòng ban", "bo_phan"), ("Thành tiền", "so_tien")],
    "C": [("Số phiếu", "so_phieu"), ("Ngày", "ngay"), ("Bộ phận", "bo_phan"),
          ("Nội dung", "noi_dung"), ("Số tiền", "so_tien"),
          ("Ghi chú", "ghi_chu")],
}
# tháng: (tên sheet, kiểu cột, số dòng phía trên bảng, số dòng trống chen)
CAU_HINH = {
    1: ("T01", "A", 3, 1), 2: ("Tháng 2", "B", 0, 2), 3: ("T3-2026", "C", 2, 0),
    4: ("thang 04", "A", 3, 1), 5: ("T05", "B", 3, 0), 6: ("T6 ", "A", 0, 2),
}


def tao_phieu(thang):
    """Danh sách phiếu chi thật của một tháng, sắp theo ngày."""
    ngay_lam = [d for d in range(1, 29) if date(2026, thang, d).weekday() < 6]
    phieu = []
    for d in sorted(rng.choice(ngay_lam) for _ in range(rng.randint(24, 36))):
        nd = rng.choice(list(NOI_DUNG))
        thap, cao = NOI_DUNG[nd]
        phieu.append({"ngay": datetime(2026, thang, d), "noi_dung": nd,
                      "bo_phan": rng.choice(BO_PHAN),
                      "so_tien": rng.randint(thap, cao) // 5 * 5 * 1000,
                      "ghi_chu": "Có hóa đơn" if rng.random() < 0.3 else None})
    for k, p in enumerate(phieu, start=1):
        p["so_phieu"] = f"PC26{thang:02d}-{k:03d}"
    return phieu


def ghi_sheet(ws, thang, kieu, so_dong_tren, so_trong, phieu,
              ngay_chu=False, tien_chu=False, sai_nam=()):
    """Ghi một sheet tháng; trả về địa chỉ ô 'Cộng tháng' (hoặc None)."""
    cot = KIEU_COT[kieu]
    if so_dong_tren:  # tiêu đề phía trên bảng, có ô gộp
        ws.cell(1, 1, f"SỔ CHI PHÍ VĂN PHÒNG - THÁNG {thang:02d}/2026")
        ws.merge_cells(start_row=1, start_column=1, end_row=1,
                       end_column=len(cot))
        if so_dong_tren == 3:
            ws.cell(2, 1, "Đơn vị tính: đồng")
    dong = so_dong_tren + 1
    for j, (ten, _) in enumerate(cot, start=1):
        ws.cell(dong, j, ten)
    j_cua = {thong_tin: j for j, (_, thong_tin) in enumerate(cot, start=1)}
    chen = set(rng.sample(range(2, len(phieu)), so_trong)) if phieu else set()
    dau = dong + 1
    for k, p in enumerate(phieu):
        dong += 2 if k in chen else 1          # chừa một dòng trống
        gt = dict(p)
        if k in sai_nam:
            gt["ngay"] = p["ngay"].replace(year=2025)
        if ngay_chu:
            gt["ngay"] = gt["ngay"].strftime("%d/%m/%Y")
        if tien_chu and k % 2 == 0:
            gt["so_tien"] = so_vn(p["so_tien"]) + (" đ" if k % 4 == 0 else "")
        for thong_tin, j in j_cua.items():
            o = ws.cell(dong, j, gt[thong_tin])
            if isinstance(gt[thong_tin], datetime):
                o.number_format = "dd/mm/yyyy"
            elif isinstance(gt[thong_tin], int):
                o.number_format = "#,##0"
    for j in range(1, len(cot) + 1):
        ws.column_dimensions[get_column_letter(j)].width = 18
    if not phieu:
        return None
    dong += 1  # dòng "Cộng tháng" dùng công thức, như người nhập vẫn làm
    chu = get_column_letter(j_cua["so_tien"])
    ws.cell(dong, j_cua["noi_dung"], "Cộng tháng")
    ws.cell(dong, j_cua["so_tien"], f"=SUM({chu}{dau}:{chu}{dong - 1})")
    return f"{chu}{dong}"


wb = Workbook()
hd = wb.active
hd.title = "Hướng dẫn"
for i, chu in enumerate(["Hướng dẫn nhập sổ chi phí",
                         "Mỗi tháng một sheet, mỗi phiếu chi một dòng.",
                         "Số tiền ghi bằng đồng, không ghi số lẻ."], start=1):
    hd.cell(i, 1, chu)
tong_hop = wb.create_sheet("Tổng hợp")
tong_hop.append(["Tháng", "Tổng chi (đ)"])

tat_ca = []
for thang, (ten, kieu, tren, trong) in CAU_HINH.items():
    phieu = tao_phieu(thang)
    tat_ca += phieu
    o_cong = ghi_sheet(wb.create_sheet(ten), thang, kieu, tren, trong, phieu,
                       ngay_chu=(thang == 4), tien_chu=(thang == 4),
                       sai_nam=(3, 17) if thang == 5 else ())
    tong_hop.append([ten.strip(), f"='{ten}'!{o_cong}"])
    if thang == 2:  # bản cũ của tháng 2: 12 dòng đầu, 3 số tiền khác, bị ẩn
        cu = [dict(p) for p in phieu[:12]]
        for p in cu[2:9:3]:
            p["so_tien"] += 500_000
        an = wb.create_sheet("T02 (bản cũ)")
        ghi_sheet(an, 2, "B", 0, 0, cu)
        an.sheet_state = "hidden"

ghi_sheet(wb.create_sheet("T07"), 7, "A", 3, 0, [])  # tháng 7 chưa có phiếu
dm = wb.create_sheet("Danh mục")
dm.append(["Mã", "Bộ phận"])
for ma, bp in zip(["HC", "KD", "KT", "KV", "KTH"], BO_PHAN):
    dm.append([ma, bp])
wb.save(FILE)

tong = sum(p["so_tien"] for p in tat_ca)
print(f"Đã tạo {FILE}: {len(wb.sheetnames)} sheet, seed 2026")
print("  " + " | ".join(f"'{t}'" for t in wb.sheetnames[:6]))
print("  " + " | ".join(f"'{t}'" for t in wb.sheetnames[6:]))
print(f"Phiếu chi thật tháng 1-6: {len(tat_ca)} phiếu, tổng {so_vn(tong)} đ")
print("Lỗi cài sẵn:")
print("  3 kiểu dòng tên cột; dòng tên cột nằm ở dòng 1, 3 hoặc 4")
print("  sheet 'T3-2026' đảo thứ tự cột và có thêm cột Ghi chú")
print("  sheet ẩn 'T02 (bản cũ)': 12 dòng, 3 số tiền khác bản chính")
print("  cuối mỗi sheet tháng: dòng 'Cộng tháng' dùng công thức SUM")
print("  6 dòng trống chen giữa bảng")
print("  sheet 'thang 04': ngày gõ dạng chữ, một nửa ô tiền là chữ")
print("  2 phiếu tháng 5 gõ nhầm năm thành 2025")
print("  sheet 'T07' mới có dòng tên cột, chưa có phiếu nào")
