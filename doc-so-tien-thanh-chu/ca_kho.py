"""Bảng ca khó: những số dễ đọc sai nhất, kèm cách viết đúng."""
import csv

from doc_so import dinh_dang, doc_so_tien

CA_KHO = [  # (số tiền, cách viết đúng theo quy ước của video)
    (0, "Không đồng"),
    (10, "Mười đồng"),
    (11, "Mười một đồng"),
    (15, "Mười lăm đồng"),
    (21, "Hai mươi mốt đồng"),
    (24, "Hai mươi tư đồng"),
    (105, "Một trăm linh năm đồng"),
    (110, "Một trăm mười đồng"),
    (1_005_000, "Một triệu không trăm linh năm nghìn đồng"),
    (1_250_000, "Một triệu hai trăm năm mươi nghìn đồng"),
    (2_000_500, "Hai triệu năm trăm đồng"),
    (15_000_000, "Mười lăm triệu đồng"),
    (1_000_000_000, "Một tỷ đồng"),
    (3_021_000_000, "Ba tỷ không trăm hai mươi mốt triệu đồng"),
]


def cham_diem(ham_doc):
    """Chạy một hàm đọc số trên mọi ca khó, in từng dòng, trả về số ca đúng."""
    dung = 0
    for so, dap_an in CA_KHO:
        ket_qua = ham_doc(so)
        dau = "✓" if ket_qua == dap_an else "✗"
        dung += dau == "✓"
        print(f"{dau} {dinh_dang(so):>13} → {ket_qua}")
    return dung


if __name__ == "__main__":
    dung = cham_diem(doc_so_tien)
    print(f"Hàm đọc số: đúng {dung}/{len(CA_KHO)} ca")
    tieu_bieu = [15, 21, 24, 105, 1_005_000, 1_250_000, 3_021_000_000]
    with open("ca_kho.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Số", "Hàm đọc thành"])
        w.writerows([dinh_dang(so), doc_so_tien(so)] for so in tieu_bieu)
