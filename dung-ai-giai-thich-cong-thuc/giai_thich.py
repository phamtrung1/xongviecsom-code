"""Bóc công thức thành dàn ý NẾU / THÌ và tạo sẵn câu hỏi gửi AI.

Chạy: python giai_thich.py [goc|ai_viet|da_sua]
"""
import sys
import textwrap
from collections import Counter
from pathlib import Path

import excel_mini as em
from cong_thuc import CAC_BAN, COT, TEN_BAN

TEN_NGAN = {"A2": "MaNV", "D2": "DoanhSo", "E2": "ChiTieu",
            "F2": "NghiKP", "G2": "ThamNien"}


def doi_ten(n, bien):
    """Thay ô và tên trong LET bằng tên cột dễ đọc."""
    if n[0] == "o":
        return ("ten", TEN_NGAN.get(n[1], n[1]))
    if n[0] == "ten" and n[1] in bien:
        return doi_ten(bien[n[1]], bien)
    if n[0] in ("am", "pt"):
        return (n[0], doi_ten(n[1], bien))
    if n[0] == "phep":
        return ("phep", n[1], doi_ten(n[2], bien), doi_ten(n[3], bien))
    if n[0] == "ham":
        return ("ham", n[1], [doi_ten(x, bien) for x in n[2]])
    return n


def chuoi_dieu_kien(n):
    """Trải IF lồng nhau / IFS / LET thành danh sách (điều kiện, kết quả)."""
    bien = {}
    while n[0] == "ham" and n[1] == "LET":
        ds = n[2]
        for j in range(0, len(ds) - 1, 2):
            bien[ds[j][1]] = ds[j + 1]
        n = ds[-1]
    buoc, con_lai = [], None
    while True:
        if n[0] == "ham" and n[1] == "IF":
            buoc.append((n[2][0], n[2][1]))
            n = n[2][2]
            continue
        if n[0] == "ham" and n[1] == "IFS":
            ds = n[2]
            for j in range(0, len(ds), 2):
                buoc.append((ds[j], ds[j + 1]))
            if buoc and buoc[-1][0] == ("dung_sai", True):
                con_lai = buoc.pop()[1]
            break
        con_lai = n
        break
    return bien, buoc, con_lai


def do_sau(n):
    if n[0] == "ham":
        return 1 + max((do_sau(x) for x in n[2]), default=0)
    if n[0] == "phep":
        return max(do_sau(n[2]), do_sau(n[3]))
    if n[0] in ("am", "pt"):
        return do_sau(n[1])
    return 0


def dem_ham(n, c):
    if n[0] == "ham":
        c[n[1]] += 1
        for x in n[2]:
            dem_ham(x, c)
    elif n[0] == "phep":
        dem_ham(n[2], c)
        dem_ham(n[3], c)
    elif n[0] in ("am", "pt"):
        dem_ham(n[1], c)
    return c


ten_ban = sys.argv[1] if len(sys.argv) > 1 else "goc"
ct = CAC_BAN[ten_ban]
cay = em.doc(ct)
c = dem_ham(cay, Counter())
mot_dong = " ".join(ct.split())
print(f"Công thức {TEN_BAN[ten_ban]}: {len(mot_dong)} ký tự, "
      f"lồng sâu {do_sau(cay)} tầng hàm")
print("Số lần dùng hàm: " + ", ".join(f"{k} {v}" for k, v in c.items()))
print("-" * 60)

bien, buoc, con_lai = chuoi_dieu_kien(cay)
for i, (dk, kq) in enumerate(buoc, 1):
    print(f"{i}. NẾU {em.viet(doi_ten(dk, bien))}")
    print(f"   THÌ {em.viet(doi_ten(kq, bien))}")
if con_lai is not None:
    print(f"{len(buoc) + 1}. CÒN LẠI {em.viet(doi_ten(con_lai, bien))}")
print("-" * 60)

if ten_ban == "goc":
    cot = "\n".join(f"  {k} = {v}" for k, v in COT.items())
    cau_hoi = (
        "Bạn là người hướng dẫn Excel cho nhân viên văn phòng.\n"
        "Công thức sau nằm ở ô H2 của bảng thưởng quý:\n"
        f"{ct}\n"
        f"Ý nghĩa các cột (dòng 1 là tiêu đề):\n{cot}\n"
        "Hãy làm 4 việc:\n"
        "1. Giải thích từng điều kiện bằng tiếng Việt, đúng thứ tự Excel"
        " kiểm tra, không bỏ sót điều kiện nào.\n"
        "2. Viết lại cho dễ đọc nhưng cho kết quả GIỐNG HỆT bản gốc"
        " ở mọi dòng.\n"
        "3. Liệt kê các giá trị biên cần thử (đúng bằng từng ngưỡng).\n"
        "4. Nếu dùng hàm mới, ghi rõ phiên bản Excel cần có.\n"
    )
    Path("cau_hoi_gui_ai.txt").write_text(cau_hoi, encoding="utf-8")
    print("Đã ghi cau_hoi_gui_ai.txt (chỉ có công thức và tên cột,")
    print("không có tên người hay số tiền thật). Nội dung:")
    for dong in cau_hoi.splitlines():
        if dong.startswith("="):  # công thức dài: ngắt sau dấu phẩy
            phan, cac_phan = "", []
            for manh in dong.split(","):
                if phan and len(phan) + len(manh) > 74:
                    cac_phan.append(phan)
                    phan = ""
                phan += manh + ","
            cac_phan.append(phan[:-1])
        else:
            cac_phan = textwrap.wrap(dong, 76) or [""]
        for phan in cac_phan:
            print("  " + phan)
