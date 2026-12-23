"""Tạo sổ quỹ tiền mặt mẫu 6 tháng đầu năm 2026 (dữ liệu giả lập, seed cố định).

Mỗi tháng một sheet (T01 ... T06). Cố ý cài những lỗi hay gặp ở sổ quỹ làm
tay: tên cột mỗi tháng một kiểu, số tiền và ngày gõ dạng chữ, dòng "Số dư đầu
kỳ" và "Cộng phát sinh" nằm xen trong bảng, và một chỗ tính tồn bị lệch.
"""
import calendar
import json
import random
from datetime import datetime

from openpyxl import Workbook

from ham_so_quy import so_vn

rng = random.Random(2026017)
TON_DAU_NAM = 85_400_000
NAM = 2026
TEN = ["Lan", "Hùng", "Mai", "Tuấn", "Hà", "Nam", "Phương"]

# (nhóm, hướng, trọng số, các mẫu diễn giải, (min, max, bước) số tiền)
LOAI = [
    ("ban_hang", "thu", 22, ["Thu tiền bán hàng lẻ", "Thu bán hàng khách lẻ",
                             "Thu tiền khách lẻ mua hàng",
                             "THU BAN HANG TAI QUAY"], (2_000_000, 18_000_000, 10_000)),
    ("rut_nh", "thu", 3, ["Rút ngân hàng nhập quỹ",
                          "Rút tiền gửi nhập quỹ tiền mặt"], (20_000_000, 60_000_000, 1_000_000)),
    ("hoan_ung", "thu", 4, ["Hoàn ứng đi công tác - {ten}",
                            "Nhân viên {ten} hoàn tạm ứng"], (500_000, 5_000_000, 50_000)),
    ("thu_khac", "thu", 3, ["Thu tiền phạt trễ hạn hợp đồng", "Thu hồi tiền đặt cọc",
                            "Thu tiền thanh lý bao bì"], (200_000, 2_000_000, 50_000)),
    ("vpp", "chi", 9, ["Mua giấy A4, bút bi", "Mua văn phòng phẩm tháng {m}",
                       "mua van phong pham", "Mua mực in máy văn phòng"], (120_000, 1_800_000, 5_000)),
    ("dien_nuoc", "chi", 4, ["Thanh toán tiền điện tháng {m}", "Tiền nước văn phòng",
                             "Cước internet tháng {m}"], (800_000, 4_500_000, 5_000)),
    ("van_chuyen", "chi", 12, ["Phí giao hàng nội thành", "Tiền xăng xe giao hàng",
                               "Chi ship hàng cho khách",
                               "Phí vận chuyển hàng về kho"], (80_000, 2_500_000, 5_000)),
    ("luong", "chi", 8, ["Tạm ứng công tác cho {ten}", "Ứng lương đợt 1 - {ten}",
                         "Chi lương thời vụ"], (3_000_000, 15_000_000, 100_000)),
    ("tiep_khach", "chi", 6, ["Chi tiếp khách đối tác", "Cafe tiếp khách",
                              "Ăn trưa làm việc với khách"], (300_000, 3_000_000, 10_000)),
    ("sua_chua", "chi", 4, ["Sửa chữa máy lạnh phòng họp", "Bảo trì máy in",
                            "Sửa chữa cửa kho"], (400_000, 6_000_000, 10_000)),
    ("nop_nh", "chi", 5, ["Nộp ngân hàng", "Nộp tiền vào ngân hàng cuối ngày"],
     (20_000_000, 50_000_000, 1_000_000)),
    ("chi_khac", "chi", 6, ["Chi theo đề nghị phòng hành chính", "Chi lặt vặt",
                            "Mua nước uống cho kho", "Chi theo đề nghị chị Hà"],
     (100_000, 2_000_000, 10_000)),
]

# Ba kiểu tên cột và số dòng tiêu đề phụ khác nhau theo từng tháng
KIEU_COT = {
    "A": ["Ngày", "Số phiếu", "Diễn giải", "Thu", "Chi", "Tồn"],
    "B": ["Ngày tháng", "Số CT", "Nội dung", "Số tiền thu", "Số tiền chi", "Tồn quỹ"],
    "C": ["Ngày", "Số phiếu", "Diễn giải", "Phiếu thu", "Phiếu chi", "Tồn"],
}
KIEU_THANG = {1: "A", 2: "A", 3: "B", 4: "A", 5: "B", 6: "C"}
DONG_PHU = {1: 3, 2: 2, 3: 2, 4: 3, 5: 3, 6: 4}  # số dòng phía trên tên cột
LECH_TON = 100_000  # tháng 4: gõ tồn lệch từ một dòng chi, kéo theo các dòng sau


def tien_dang_chu(so):
    """Gõ tiền thành chữ theo 3 kiểu hay gặp."""
    cham = so_vn(so)
    return rng.choice([cham, cham.replace(".", ","), cham + " đ"])


def tao_thang(m, ton_dau, so_thu, so_chi):
    ngay_cuoi = calendar.monthrange(NAM, m)[1]
    ngay = sorted(rng.randint(1, ngay_cuoi) for _ in range(rng.randint(34, 46)))
    giao_dich, ton = [], ton_dau
    for d in ngay:
        loai = rng.choices(LOAI, weights=[x[2] for x in LOAI])[0]
        if loai[1] == "chi":
            gioi_han = ton - 3_000_000
            if gioi_han < 1_000_000 or (loai[0] == "nop_nh" and gioi_han < 25_000_000):
                loai = LOAI[1]  # quỹ mỏng: rút ngân hàng về trước
        lo, hi, buoc = loai[4]
        tien = rng.randrange(lo, hi + 1, buoc)
        if loai[1] == "chi":
            tien = min(tien, (ton - 3_000_000) // buoc * buoc)
        mau = rng.choice(loai[3]).format(ten=rng.choice(TEN), m=m)
        if loai[1] == "thu":
            so_thu += 1
            ma = f"PT{so_thu:03d}"
            ton += tien
        else:
            so_chi += 1
            ma = f"PC{so_chi:03d}"
            ton -= tien
        giao_dich.append(dict(ngay=datetime(NAM, m, d), ma=ma, mau=mau,
                              huong=loai[1], nhom=loai[0], tien=tien))
    return giao_dich, so_thu, so_chi


wb = Workbook()
wb.remove(wb.active)
ton_dau, so_thu, so_chi = TON_DAU_NAM, 0, 0
ton_so_sach = TON_DAU_NAM        # tồn đầu kỳ ghi trong sheet (kéo theo lỗi)
tong_thu = tong_chi = tong_dong = 0
o_tien_chu = o_tien = o_ngay_chu = o_ngay = 0
dong_tieu_de = []
thu_nhom, chi_nhom = {}, {}

for m in range(1, 7):
    ds, so_thu, so_chi = tao_thang(m, ton_dau, so_thu, so_chi)
    kieu = KIEU_THANG[m]
    ws = wb.create_sheet(f"T{m:02d}")
    tieu_de = ["SỔ QUỸ TIỀN MẶT", f"Tháng {m:02d}/{NAM}", "Đơn vị tính: đồng",
               "(lưu hành nội bộ)"]
    for dong in tieu_de[:DONG_PHU[m]]:
        ws.append([dong])
    ws.append([])
    ws.append(KIEU_COT[kieu])
    dong_tieu_de.append(ws.max_row)
    ton = ton_so_sach
    ws.append([None, None, "Số dư đầu kỳ", None, None, ton])
    thu_thang = chi_thang = 0
    da_lech = False
    for k, g in enumerate(ds, start=1):
        la_thu = g["huong"] == "thu"
        ton_that = g["tien"] if la_thu else -g["tien"]
        ton += ton_that
        if m == 4 and not da_lech and k >= 18 and not la_thu:
            ton += LECH_TON            # tính tồn bằng số chi nhỏ hơn thật
            da_lech = True
        o_ngay += 1
        ngay = g["ngay"]
        if kieu != "A" and rng.random() < 0.5:
            ngay = ngay.strftime("%d/%m/%Y")
            o_ngay_chu += 1
        o_tien += 1
        tien = g["tien"]
        if kieu != "A" and rng.random() < 0.5:
            tien = tien_dang_chu(tien)
            o_tien_chu += 1
        ws.append([ngay, g["ma"], g["mau"], tien if la_thu else None,
                   None if la_thu else tien, ton])
        if isinstance(ngay, datetime):
            ws.cell(ws.max_row, 1).number_format = "dd/mm/yyyy"
        if la_thu:
            thu_thang += g["tien"]
            thu_nhom[g["nhom"]] = thu_nhom.get(g["nhom"], 0) + g["tien"]
        else:
            chi_thang += g["tien"]
            chi_nhom[g["nhom"]] = chi_nhom.get(g["nhom"], 0) + g["tien"]
    ws.append([None, None, "Cộng phát sinh", thu_thang, chi_thang, ton])
    ton_so_sach = ton                      # tháng sau chép tồn cuối của sổ
    ton_dau = ton_dau + thu_thang - chi_thang  # tồn đúng theo phát sinh
    tong_thu += thu_thang
    tong_chi += chi_thang
    tong_dong += len(ds)

ghi_chu = wb.create_sheet("Ghi chu")
ghi_chu.append(["Quỹ tiền mặt - thủ quỹ giữ"])
ghi_chu.append(["Sheet Mau dùng để sao chép sang tháng mới"])
wb.create_sheet("Mau").append(["Ngày", "Số phiếu", "Diễn giải", "Thu", "Chi", "Tồn"])
wb.save("so_quy_2026.xlsx")

json.dump({"tong_thu": tong_thu, "tong_chi": tong_chi, "so_dong": tong_dong,
           "ton_cuoi_dung": ton_dau, "ton_dau_nam": TON_DAU_NAM},
          open("dap_an.json", "w"))

print("Đã tạo so_quy_2026.xlsx: 6 sheet tháng + 2 sheet phụ (Ghi chu, Mau)")
print(f"Giao dịch: {tong_dong} dòng, tồn đầu năm {so_vn(TON_DAU_NAM)} đ")
print(f"Dòng tên cột nằm ở dòng: {', '.join(map(str, dong_tieu_de))}")
print(f"3 kiểu tên cột, {o_tien_chu}/{o_tien} ô tiền và "
      f"{o_ngay_chu}/{o_ngay} ô ngày gõ dạng chữ")
print("Cài sẵn 1 chỗ tính tồn bị lệch ở tháng 4 (kéo theo tháng 5, 6)")
