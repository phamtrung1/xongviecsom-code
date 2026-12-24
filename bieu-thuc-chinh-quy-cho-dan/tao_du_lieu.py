"""Tạo file nhật ký chăm sóc khách hàng GIẢ LẬP, tháng 11/2026.

Cột "Ghi chú" do nhân viên gõ tự do: mã đơn, số điện thoại, email, mã số
thuế lẫn trong câu chữ, mỗi người một kiểu viết. Dữ liệu tổng hợp (tên giả,
số giả), seed cố định 78. Kèm file đáp án để chấm script tách thông tin.
"""
import csv
import random
import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd

rd = random.Random(78)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ",
      "Ngô", "Dương", "Lý", "Hồ", "Trịnh", "Phan", "Mai"]
TEN = [("chị", "Lan", "lan"), ("anh", "Hùng", "hung"), ("chị", "Thảo", "thao"),
       ("anh", "Minh", "minh"), ("chị", "Quyên", "quyen"), ("anh", "Đức", "duc"),
       ("chị", "Hạnh", "hanh"), ("anh", "Tâm", "tam"), ("chị", "Phương", "phuong"),
       ("anh", "Khoa", "khoa"), ("chị", "Yến", "yen"), ("anh", "Sơn", "son"),
       ("chị", "Trang", "trang"), ("anh", "Bảo", "bao"), ("chị", "Ngọc", "ngoc"),
       ("anh", "Vinh", "vinh")]
MIEN = ["gmail.com", "outlook.com", "yahoo.com", "congtyanphu.vn",
        "noithatminhlong.com.vn", "xaydunghoaan.vn"]
NV_CSKH = ["Hằng", "Tuấn", "Vy", "Khoa"]
QUAN = ["Quận 7", "Thủ Đức", "Cầu Giấy", "Hải Châu", "Ninh Kiều", "Gò Vấp"]
DAU = ["032", "033", "035", "036", "038", "039", "056", "058", "070", "076",
       "077", "079", "081", "083", "084", "085", "086", "088", "089", "090",
       "091", "093", "094", "096", "097", "098", "099"]
KIEU_SDT = ["10 số liền", "dấu chấm", "dấu cách", "gạch ngang", "+84", "84"]
dem = Counter()


def so_dt():
    return rd.choice(DAU) + "".join(rd.choice("0123456789") for _ in range(7))


def viet_sdt(s, kieu=None):
    kieu = kieu or rd.choices(KIEU_SDT, weights=[30, 22, 20, 8, 12, 8])[0]
    dem["SĐT " + kieu] += 1
    a, b, c = s[:4], s[4:7], s[7:]
    return {"10 số liền": s, "dấu chấm": f"{a}.{b}.{c}",
            "dấu cách": f"{a} {b} {c}", "gạch ngang": f"{a}-{b}-{c}",
            "+84": f"+84 {s[1:4]} {s[4:7]} {s[7:]}", "84": "84" + s[1:]}[kieu]


def ma_don():
    so = f"{rd.randint(100000, 999999)}"
    kieu = rd.choices(["DH", "dh", "DH-", "DH "], weights=[55, 15, 18, 12])[0]
    dem["Mã đơn kiểu " + kieu + "123456"] += 1
    return "DH" + so, kieu + so


def email(ten_kd, co_so=False):
    ho = rd.choice(["nguyen", "tran", "le", "pham", "vo", "do"])
    if co_so:                                 # tên email chứa dãy giống SĐT
        dung = f"{ten_kd}{so_dt()}@gmail.com"
        dem["Email chứa dãy giống SĐT"] += 1
        return dung, dung
    ten = rd.choice([f"{ten_kd}.{ho}", f"{ho}{ten_kd}{rd.randint(80, 99)}",
                     f"{ten_kd}_{ho}"])
    dung = f"{ten}@{rd.choice(MIEN)}"
    viet = dung
    if rd.random() < 0.2:
        viet = ten.capitalize() + "@" + dung.split("@")[1].capitalize()
        dem["Email viết hoa"] += 1
    return dung, viet


def mst():
    so = rd.choice(["01", "03", "08"]) + "".join(
        rd.choice("0123456789") for _ in range(8))
    if rd.random() < 0.3:
        so += f"-00{rd.randint(1, 3)}"
    dem["MST đầu 03/08 (giống SĐT)" if so[:2] != "01" else "MST đầu 01"] += 1
    return so, rd.choice(["MST ", "MST: ", "mst "]) + so


def dong():
    """Một ô ghi chú và đáp án đúng của nó."""
    xung, ten, ten_kd = rd.choice(TEN)
    kh =f"{xung} {rd.choice(HO)} {ten}"
    kh_hoa = kh[0].upper() + kh[1:]
    d = {"ma": [], "sdt": [], "email": [], "mst": [], "huy": "", "kt": []}
    loai = rd.choices(
        ["hoi_don", "hoa_don", "dia_chi", "huy", "bao_gia", "chuyen_khoan",
         "khong_lien_he", "so_cu", "so_ban", "sai_dau_so", "trung_so",
         "email_so"],
        weights=[28, 14, 11, 10, 10, 8, 5, 3, 3, 2, 4, 2])[0]
    d["loai"] = loai
    if loai not in ("khong_lien_he", "bao_gia"):
        dung, viet_ma = ma_don()
        d["ma"].append(dung)
    if loai == "hoi_don":
        s = so_dt(); d["sdt"].append(s)
        t = (f"{kh_hoa} gọi hỏi đơn {viet_ma}, cần giao trước "
             f"{rd.randint(1, 28)}/12. SĐT {viet_sdt(s)}.")
    elif loai == "hoa_don":
        so_mst, viet_mst = mst(); d["mst"].append(so_mst)
        e, ve = email(ten_kd); d["email"].append(e)
        cuoi = rd.choice(["", "."])
        if cuoi:
            dem["Email có dấu chấm cuối câu"] += 1
        t = (f"{kh_hoa} cần xuất hóa đơn cho {viet_ma}, {viet_mst}, "
             f"gửi về {ve}{cuoi}")
    elif loai == "dia_chi":
        s1, s2 = so_dt(), so_dt(); d["sdt"] += [s1, s2]
        t = (f"Đổi địa chỉ giao {viet_ma} sang {rd.choice(QUAN)}. Liên hệ "
             f"{viet_sdt(s1)}{rd.choice([' hoặc ', '/', ', '])}{viet_sdt(s2)}")
    elif loai == "huy":
        s = so_dt(); d["sdt"].append(s); d["huy"] = "có"
        tu = rd.choice(["hủy", "huỷ", "HỦY", "Huỷ"])
        dem["Từ hủy viết: " + tu.lower()] += 1
        t = f"Khách báo {tu} đơn {viet_ma} vì giao trễ, gọi lại {viet_sdt(s)}."
    elif loai == "bao_gia":
        s = so_dt(); d["sdt"].append(s)
        e, ve = email(ten_kd); d["email"].append(e)
        if rd.random() < 0.4:
            ve = f"({ve})"; dem["Email trong ngoặc"] += 1
        t = f"Gửi báo giá qua mail {ve} giúp {kh}. Zalo {viet_sdt(s)}"
    elif loai == "chuyen_khoan":
        e, ve = email(ten_kd); d["email"].append(e)
        tien = f"{rd.randint(15, 980) * 10000:,}".replace(",", ".")
        t = (f"Đã chuyển khoản {tien}đ cho {viet_ma}, nhờ xác nhận qua "
             f"{ve} giúp.")
    elif loai == "khong_lien_he":
        t = rd.choice(["Khách hỏi chính sách đổi trả, chưa để lại số.",
                       "Khách ghé cửa hàng hỏi giá sofa, hẹn quay lại.",
                       "Khách hỏi còn hàng màu xám không, chưa chốt."])
        d["kt"].append("Không có SĐT, email")
    elif loai == "so_cu":
        cu = "01" + "".join(rd.choice("0123456789") for _ in range(9))
        viet = f"{cu[:4]} {cu[4:7]} {cu[7:]}"
        t = f"Khách đọc số cũ {viet}, chưa có số mới. Đơn {viet_ma}."
        d["kt"] += ["Dãy số chưa nhận ra: " + viet, "Không có SĐT, email"]
    elif loai == "so_ban":
        ban = "028" + "".join(rd.choice("0123456789") for _ in range(8))
        viet = f"{ban[:3]} {ban[3:7]} {ban[7:]}"
        e, ve = email(ten_kd); d["email"].append(e)
        t = (f"Gọi số bàn kế toán {viet} để đối chiếu công nợ {viet_ma}, "
             f"email {ve}")
        d["kt"].append("Dãy số chưa nhận ra: " + viet)
    elif loai == "sai_dau_so":
        sai = "06" + "".join(rd.choice("0123456789") for _ in range(8))
        t = f"Số khách đưa {viet_sdt(sai, 'dấu cách')} gọi không được, {viet_ma}."
        d["kt"] += ["Số lạ: " + sai, "Không có SĐT, email"]
    elif loai == "trung_so":
        s = so_dt(); d["sdt"].append(s)
        t = (f"{kh_hoa} nhắn Zalo {viet_sdt(s, '10 số liền')}, gọi "
             f"lại cũng số {viet_sdt(s, 'dấu chấm')}. Đơn {viet_ma}.")
    else:                                     # email_so
        e, ve = email(ten_kd, co_so=True); d["email"].append(e)
        t = f"Khách dùng mail {ve} để nhận hóa đơn {viet_ma}."
    if rd.random() < 0.08:                    # chép từ web/Mac: dạng NFD
        t = unicodedata.normalize("NFD", t)
        dem["Dòng ở dạng NFD"] += 1
    return t, d


rows, dap_an, mau = [], [], {}
for i in range(1, 481):
    t, d = dong()
    mau.setdefault(d["loai"], i - 1)            # dòng đầu tiên của mỗi loại
    rows.append([i, f"{rd.randint(1, 30):02d}/11/2026", rd.choice(NV_CSKH), t])
    dap_an.append([i, ", ".join(d["ma"]), ", ".join(d["sdt"]),
                   ", ".join(d["email"]), ", ".join(d["mst"]), d["huy"],
                   "; ".join(d["kt"])])

Path("du_lieu").mkdir(exist_ok=True)
df = pd.DataFrame(rows, columns=["STT", "Ngày", "Nhân viên", "Ghi chú"])
df.to_excel("du_lieu/nhat_ky_cskh_T11_2026.xlsx", index=False)
with open("du_lieu/dap_an.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["STT", "Mã đơn", "SĐT", "Email", "MST", "Hủy", "Cần kiểm tra"])
    w.writerows(dap_an)
xem = [mau[k] for k in ("hoi_don", "hoa_don", "dia_chi", "huy", "bao_gia",
                        "chuyen_khoan")]
df.loc[sorted(xem), ["STT", "Ghi chú"]].to_csv("ghi_chu_tho.csv", index=False)

print("Đã tạo du_lieu/nhat_ky_cskh_T11_2026.xlsx (480 dòng ghi chú)")
print("và du_lieu/dap_an.csv (đáp án để chấm). Dữ liệu giả lập, seed 78.")
print("Các kiểu viết cài sẵn trong cột Ghi chú:")
nhom = ["SĐT ", "Mã đơn", "Email", "MST", "Từ hủy", "Dòng"]
for k in nhom:
    muc = [(ten, n) for ten, n in sorted(dem.items()) if ten.startswith(k)]
    for ten, n in muc:
        print(f"  {ten:<34}: {n:>3}")
