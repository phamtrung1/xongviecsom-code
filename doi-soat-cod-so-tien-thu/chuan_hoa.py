"""Đọc bảng kê đúng kiểu số và đưa mã đơn về một dạng chuẩn."""
import csv
import re

import pandas as pd

TIEN = ["Tiền thu hộ", "Phí vận chuyển", "Phí hoàn", "Thực trả"]


def chuan_ma(ma):
    """' dh 1017 ', 'DH1017', 'dh-1017' -> 'DH-1017'.

    Mã không đúng mẫu DH + 4 chữ số thì chỉ viết hoa, bỏ ký tự thừa,
    để lát nữa lộ ra thành "mã lạ" chứ không bị đoán bừa.
    """
    gon = re.sub(r"[^0-9A-Z]", "", str(ma).upper())
    khop = re.fullmatch(r"DH(\d{4})", gon)
    return f"DH-{khop.group(1)}" if khop else gon


def doc_bang_ke(duong_dan):
    """Tiền viết kiểu Việt Nam: dấu chấm ngăn nghìn, dấu phẩy thập phân."""
    ke = pd.read_csv(duong_dan, encoding="utf-8-sig", thousands=".",
                     decimal=",", dtype={"Mã đơn shop": str})
    ke[TIEN] = ke[TIEN].astype("int64")
    ke["Mã chuẩn"] = ke["Mã đơn shop"].map(chuan_ma)
    return ke


def kieu_loi(tho, chuan):
    if not chuan.startswith("DH-"):
        return "Sai mẫu, giữ lại"
    if tho != tho.strip():
        return "Khoảng trắng 2 đầu"
    if tho != tho.upper():
        return "Chữ thường"
    return "Dấu cách giữa" if " " in tho else "Thiếu gạch nối"


if __name__ == "__main__":
    ke = doc_bang_ke("doi_soat_dvvc_a.csv")
    print("Kiểu dữ liệu sau khi đọc lại:")
    for cot in TIEN:
        print(f"  {cot:<15} {str(ke[cot].dtype):<6} ví dụ: {ke[cot].iloc[2]}")
    doi = ke[ke["Mã đơn shop"] != ke["Mã chuẩn"]]
    print(f"Mã bị đổi khi chuẩn hóa: {len(doi)} dòng. Mỗi kiểu một ví dụ:")
    mau = {}
    for tho, chuan in zip(doi["Mã đơn shop"], doi["Mã chuẩn"]):
        mau.setdefault(kieu_loi(tho, chuan), (repr(tho), chuan))
    with open("ma_chuan_hoa.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Kiểu ghi", "Trong bảng kê", "Sau chuẩn hóa"])
        for kieu, (tho, chuan) in mau.items():
            w.writerow([kieu, tho, chuan])
            print(f"  {kieu:<19} {tho:<12} -> {chuan}")
