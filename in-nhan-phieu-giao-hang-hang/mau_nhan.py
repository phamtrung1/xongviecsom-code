"""Vẽ nhãn giao hàng khổ A6 bằng fpdf2. Đây là nhãn của shop, KHÔNG phải
vận đơn của đơn vị vận chuyển."""
from fpdf import FPDF

from cau_hinh import (CO_CHU_DIA_CHI, DONG_DIA_CHI_TOI_DA, GHI_CHU_CO_DINH,
                      KHO_NHAN, SDT_SHOP, SHOP)

W, H = KHO_NHAN
LE = 7                       # lề trong của nhãn (mm)
RONG = W - 2 * LE            # bề rộng vùng chữ


def tien(x):
    return f"{x:,}".replace(",", ".")


def sdt_dep(s):
    return f"{s[:4]} {s[4:7]} {s[7:]}"


def tao_pdf(kho=KHO_NHAN):
    pdf = FPDF(unit="mm", format=kho)
    pdf.add_font("BVP", "", "fonts/BeVietnamPro-Regular.ttf")
    pdf.add_font("BVP", "B", "fonts/BeVietnamPro-Bold.ttf")
    pdf.set_auto_page_break(False)
    return pdf


def co_chu_vua(pdf, chu):
    """Cỡ chữ lớn nhất để địa chỉ nằm gọn trong khung; None nếu không vừa."""
    lon, nho = CO_CHU_DIA_CHI
    for co in range(lon, nho - 1, -1):
        pdf.set_font("BVP", "", co)
        dong = pdf.multi_cell(RONG, co * 0.45, chu, dry_run=True,
                              output="LINES")
        if len(dong) <= DONG_DIA_CHI_TOI_DA:
            return co
    return None


def ve_nhan(pdf, d, x0, y0, so, tong):
    """Vẽ nhãn của đơn d, góc trên bên trái đặt tại (x0, y0)."""
    def chu(y, co, noi_dung, dam=False, can="L"):
        pdf.set_xy(x0 + LE, y0 + y)
        pdf.set_font("BVP", "B" if dam else "", co)
        pdf.cell(RONG, co * 0.45, noi_dung, align=can)

    pdf.set_line_width(0.4)
    pdf.rect(x0 + 4, y0 + 4, W - 8, H - 8)                    # khung nhãn
    chu(7, 8, f"TỪ: {SHOP}", dam=True)
    chu(11, 8, f"ĐT: {SDT_SHOP}")
    chu(17, 22, d["ma"], dam=True)                             # mã đơn to
    chu(19, 8, f"Nhãn {so}/{tong}", can="R")
    pdf.line(x0 + 4, y0 + 29, x0 + W - 4, y0 + 29)
    chu(31, 8, "NGƯỜI NHẬN", dam=True)
    chu(36, 14, d["ten"], dam=True)
    chu(44, 16, sdt_dep(d["sdt"]), dam=True)
    pdf.set_xy(x0 + LE, y0 + 53)                               # địa chỉ
    pdf.set_font("BVP", "", d["co_chu"])
    pdf.multi_cell(RONG, d["co_chu"] * 0.45, d["dia_chi"], align="L")
    pdf.line(x0 + 4, y0 + 66, x0 + W - 4, y0 + 66)
    chu(68, 8, f"HÀNG ({sum(sl for sl, _ in d['hang'])} món)", dam=True)
    for i, (sl, sp) in enumerate(d["hang"]):
        chu(73 + 5 * i, 10, f"{sl} x {sp}")
    if d["ghi_chu"]:
        chu(89, 9, f"Khách dặn: {d['ghi_chu']}")
    chu(95, 10, GHI_CHU_CO_DINH, dam=True, can="C")
    pdf.rect(x0 + LE, y0 + 102, RONG, 27)                      # ô tiền
    if d["thu_ho"]:
        chu(104, 9, "THU HỘ NGƯỜI NHẬN (COD)", can="C")
        chu(110, 24, f"{tien(d['thu_ho'])} đ", dam=True, can="C")
        phi = f"phí giao {tien(d['ship'])}" if d["ship"] else "miễn phí giao"
        chu(122, 8, f"Tiền hàng {tien(d['tien_hang'])} + {phi}", can="C")
    else:
        chu(108, 16, "ĐÃ CHUYỂN KHOẢN", dam=True, can="C")
        chu(118, 9, "Không thu tiền người nhận", can="C")
    chu(134, 7, "Nhãn của shop, in bằng Python, không phải vận đơn", can="C")


def ve_duong_cat(pdf):
    """Đường cắt nét đứt chia trang A4 thành 4 ô A6."""
    pdf.set_line_width(0.2)
    pdf.set_dash_pattern(dash=2, gap=2)
    pdf.line(105, 0, 105, 297)
    pdf.line(0, 148.5, 210, 148.5)
    pdf.set_dash_pattern()
