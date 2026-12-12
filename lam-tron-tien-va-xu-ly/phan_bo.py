"""Chia một tổng tiền cho nhiều dòng theo trọng số, tổng luôn khớp từng đồng.

Cách làm: tính phần chia chính xác bằng phân số (không dùng số thực), lấy
phần nguyên của mỗi dòng, rồi phát nốt số đồng còn dư cho các dòng có phần
lẻ lớn nhất. Chỉ dùng cho tiền không âm."""
import math
from fractions import Fraction

from openpyxl import Workbook, load_workbook


def vn(n):
    """1250000 -> '1.250.000'."""
    return f"{n:,}".replace(",", ".")


def lam_tron(x):
    """Làm tròn nửa lên về số nguyên (x là Fraction không âm)."""
    return math.floor(x + Fraction(1, 2))


def so_chuan(gia_tri, ten):
    """Đổi giá trị ô thành phân số; từ chối chữ, ô trống, số âm."""
    if isinstance(gia_tri, bool) or not isinstance(gia_tri, (int, float)):
        raise ValueError(f"{ten} phải là số, đang là {gia_tri!r}")
    if gia_tri < 0:
        raise ValueError(f"{ten} không được âm: {gia_tri}")
    return Fraction(str(gia_tri))          # 120.5 -> 241/2, không dính sai số


def chia_chinh_xac(tong, trong_so, don_vi=1):
    """Trả về danh sách số tiền (bội số của don_vi) có tổng đúng bằng tong."""
    tien = so_chuan(tong, "Tổng tiền")
    if tien % don_vi:
        raise ValueError(f"Tổng tiền {vn(tong) if tien.denominator == 1 else tong}"
                         f" không chia hết cho {vn(don_vi)}")
    tong = tien
    if not trong_so:
        raise ValueError("Không có dòng nào để chia")
    w = [so_chuan(x, f"Trọng số dòng {i}") for i, x in enumerate(trong_so, 1)]
    if sum(w) == 0:
        raise ValueError("Tổng trọng số bằng 0, không có cơ sở để chia")
    chinh_xac = [tong / don_vi * x / sum(w) for x in w]
    nguyen = [math.floor(c) for c in chinh_xac]
    con_du = int(tong / don_vi) - sum(nguyen)        # số đồng chưa phát
    le = [c - n for c, n in zip(chinh_xac, nguyen)]
    uu_tien = sorted(range(len(w)), key=lambda i: (-le[i], i))
    for i in uu_tien[:con_du]:
        nguyen[i] += 1
    return [n * don_vi for n in nguyen]


def doc_bang(duong_dan="chi_phi_chung.xlsx"):
    """Đọc tổng tiền và các dòng (mã, tên, diện tích) từ file Excel."""
    wb = load_workbook(duong_dan, data_only=True)
    tong = wb["Tổng"]["B2"].value
    dong = list(wb["Đơn vị"].iter_rows(min_row=2, values_only=True))
    return tong, dong


if __name__ == "__main__":
    tong, dong = doc_bang()
    tien = chia_chinh_xac(tong, [d[2] for d in dong])
    wb = Workbook()
    ws = wb.active
    ws.title = "Phân bổ"
    ws.append(["Mã đơn vị", "Đơn vị", "Diện tích (m2)",
               "Số tiền phân bổ (đồng)", "Ghi chú"])
    nhieu_hon = 0
    for d, t in zip(dong, tien):
        chinh = Fraction(tong) * Fraction(str(d[2])) / sum(
            Fraction(str(x[2])) for x in dong)
        ghi = "+1 đồng do phát phần dư" if t > chinh else ""
        nhieu_hon += bool(ghi)
        ws.append([d[0], d[1], d[2], t, ghi])
    ws.append(["", "Tổng", "", sum(tien), ""])
    wb.save("phan_bo_xong.xlsx")
    print(f"Tổng cần chia : {vn(tong)} đồng")
    print(f"Tổng đã chia  : {vn(sum(tien))} đồng")
    print(f"Chênh lệch    : {sum(tien) - tong} đồng")
    print(f"Số dòng được cộng thêm 1 đồng: {nhieu_hon}/{len(dong)}")
    print("Đã ghi phan_bo_xong.xlsx")
