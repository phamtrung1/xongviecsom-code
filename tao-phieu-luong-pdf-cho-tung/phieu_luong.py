"""Đọc bảng lương, tính thực lĩnh, vẽ phiếu lương MẪU MINH HỌA ra PDF."""
import os

import pandas as pd
from fpdf import FPDF

# Mật khẩu chủ: để nhân sự mở được mọi phiếu. Thật thì đặt qua biến môi
# trường; chuỗi sau chỉ là giá trị cho bản demo.
MAT_KHAU_CHU = os.environ.get("MAT_KHAU_NHAN_SU", "nhan-su-demo-2026")

CONG_TY = "CÔNG TY CP NỘI THẤT SÔNG HƯƠNG (tên giả định)"
KY_LUONG = "THÁNG 11/2026"
NGAY_CONG_CHUAN = 25
HE_SO_TANG_CA = 1.5                     # hệ số MẪU, hãy theo quy chế của bạn
GHI_CHU = "Mẫu minh họa tạo bằng Python, không phải biểu mẫu chính thức"
COT_TIEN = ["Lương cơ bản", "Phụ cấp", "Thưởng", "Trích theo lương",
            "Tạm ứng"]
COT_CAN = ["Mã NV", "Họ tên", "Phòng ban", "Ngày công", "Giờ tăng ca"]


def dinh_dang(n):
    """1250000 -> '1.250.000' (dấu chấm ngăn cách hàng nghìn)."""
    return f"{n:,}".replace(",", ".")


def lam_tron_nghin(x):
    return int(x / 1000 + 0.5) * 1000


def doc_bang_luong(duong_dan):
    """Trả về (bảng lương, từ điển mật khẩu). Dừng nếu thiếu cột."""
    bang = pd.read_excel(duong_dan, sheet_name="Bảng lương",
                         dtype={"Mã NV": str, "Họ tên": str, "Phòng ban": str})
    thieu = [c for c in COT_CAN + COT_TIEN if c not in bang.columns]
    if thieu:
        raise SystemExit(f"Thiếu cột trong bảng lương: {', '.join(thieu)}")
    bang["Mã NV"] = bang["Mã NV"].str.strip()
    if bang["Mã NV"].duplicated().any():
        raise SystemExit("Có mã nhân viên bị trùng, hãy sửa trước khi in.")
    mk = pd.read_excel(duong_dan, sheet_name="Mật khẩu", dtype=str)
    return bang, dict(zip(mk["Mã NV"].str.strip(), mk["Mật khẩu PDF"]))


def tinh_phieu(r):
    """Từ một dòng bảng lương ra các khoản của phiếu (số nguyên, đồng)."""
    luong_cong = lam_tron_nghin(
        r["Lương cơ bản"] * r["Ngày công"] / NGAY_CONG_CHUAN)
    tang_ca = lam_tron_nghin(r["Lương cơ bản"] / NGAY_CONG_CHUAN / 8
                             * r["Giờ tăng ca"] * HE_SO_TANG_CA)
    thu_nhap = luong_cong + int(r["Phụ cấp"]) + int(r["Thưởng"]) + tang_ca
    khau_tru = int(r["Trích theo lương"]) + int(r["Tạm ứng"])
    return {"Mã NV": r["Mã NV"], "Họ tên": r["Họ tên"],
            "Phòng ban": r["Phòng ban"], "Ngày công": int(r["Ngày công"]),
            "Giờ tăng ca": int(r["Giờ tăng ca"]),
            "Lương theo ngày công": luong_cong, "Phụ cấp": int(r["Phụ cấp"]),
            "Thưởng": int(r["Thưởng"]), "Tăng ca": tang_ca,
            "Tổng thu nhập": thu_nhap,
            "Trích theo lương": int(r["Trích theo lương"]),
            "Tạm ứng": int(r["Tạm ứng"]), "Tổng khấu trừ": khau_tru,
            "Thực lĩnh": thu_nhap - khau_tru}


def noi_dung(p):
    """Các dòng của phiếu (nhãn, giá trị, kiểu), dùng chung cho PDF và HTML."""
    return [
        ("Lương theo ngày công", p["Lương theo ngày công"], "thu"),
        ("Phụ cấp", p["Phụ cấp"], "thu"),
        ("Thưởng", p["Thưởng"], "thu"),
        (f"Tăng ca ({p['Giờ tăng ca']} giờ)", p["Tăng ca"], "thu"),
        ("Tổng thu nhập", p["Tổng thu nhập"], "tong"),
        ("Trích theo lương", p["Trích theo lương"], "tru"),
        ("Tạm ứng", p["Tạm ứng"], "tru"),
        ("Tổng khấu trừ", p["Tổng khấu trừ"], "tong"),
        ("THỰC LĨNH", p["Thực lĩnh"], "linh"),
    ]


def tao_pdf():
    """PDF khổ A5 đứng, nhúng phông Be Vietnam Pro (giấy phép OFL)."""
    pdf = FPDF(orientation="P", format=(148, 210))   # A5 đứng
    pdf.add_font("BeVietnam", "", "fonts/BeVietnamPro-Regular.ttf")
    pdf.add_font("BeVietnam", "B", "fonts/BeVietnamPro-Bold.ttf")
    pdf.set_auto_page_break(False)
    pdf.set_margins(14, 12)
    return pdf


def ve_phieu(pdf, p):
    """Vẽ một phiếu lương lên một trang mới."""
    pdf.add_page()
    pdf.rect(8, 8, 132, 194)                         # khung phiếu
    pdf.set_font("BeVietnam", "B", 9)
    pdf.multi_cell(0, 5, CONG_TY, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("BeVietnam", "B", 17)
    pdf.cell(0, 12, "PHIẾU LƯƠNG", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("BeVietnam", "", 11)
    pdf.cell(0, 6, KY_LUONG, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("BeVietnam", "", 7)
    pdf.set_text_color(170, 40, 40)
    pdf.cell(0, 5, GHI_CHU, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0)
    pdf.ln(3)
    thong_tin = [("Mã nhân viên", p["Mã NV"]), ("Họ tên", p["Họ tên"]),
                 ("Phòng ban", p["Phòng ban"]),
                 ("Ngày công", f"{p['Ngày công']} / {NGAY_CONG_CHUAN}")]
    for nhan, gia_tri in thong_tin:                 # nhãn đậm, nội dung thường
        pdf.set_font("BeVietnam", "B", 10)
        pdf.cell(34, 7, f"{nhan}:")
        pdf.set_font("BeVietnam", "", 10)
        pdf.cell(0, 7, gia_tri, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    for nhan, so, kieu in noi_dung(p):
        dau = "- " if kieu == "tru" else ""
        dam = "B" if kieu in ("tong", "linh") else ""
        pdf.set_font("BeVietnam", dam, 14 if kieu == "linh" else 10)
        cao = 11 if kieu == "linh" else 7
        if kieu in ("tong", "linh"):
            pdf.line(14, pdf.get_y(), 134, pdf.get_y())
        pdf.cell(70, cao, nhan)
        pdf.cell(0, cao, f"{dau}{dinh_dang(so)} đ", align="R",
                 new_x="LMARGIN", new_y="NEXT")
    pdf.set_y(184)
    pdf.set_font("BeVietnam", "", 7)
    pdf.cell(0, 4, "Phiếu gửi riêng cho người nhận, không chuyển tiếp.",
             align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 4, "Thắc mắc xin liên hệ bộ phận Nhân sự.", align="C")
