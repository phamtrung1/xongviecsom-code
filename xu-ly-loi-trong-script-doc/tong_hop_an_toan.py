"""Bản 2: có xử lý lỗi. Dòng sai dữ liệu được ghi lại, không làm dừng cả file;
lỗi của cả file (không có file, thiếu cột, sai bảng mã) thì dừng và giải thích."""
import csv
import sys

from doc_loi import in_loi_de_hieu
from tien import doc_so_tien

COT_CAN = ["Mã NV", "Phòng ban", "Số tiền"]


def tong_hop(duong_dan):
    tong, can_sua = {}, []
    with open(duong_dan, encoding="utf-8-sig", newline="") as f:
        doc = csv.DictReader(f)
        thieu = [c for c in COT_CAN if c not in doc.fieldnames]
        if thieu:
            raise KeyError(f"File thiếu cột {', '.join(thieu)}. "
                           f"Các cột đang có: {', '.join(doc.fieldnames)}")
        for dong in doc:
            try:
                so_tien = doc_so_tien(dong["Số tiền"])
            except ValueError:
                can_sua.append([doc.line_num, dong["Mã NV"], dong["Số tiền"]])
                continue
            phong = dong["Phòng ban"]
            tong[phong] = tong.get(phong, 0) + so_tien
    return tong, can_sua


def main():
    try:
        tong, can_sua = tong_hop(sys.argv[1])
    except (FileNotFoundError, KeyError, UnicodeDecodeError) as loi:
        in_loi_de_hieu(loi)
        sys.exit(1)
    print(f"Tổng theo phòng ban, file {sys.argv[1]}:")
    for phong, tien in sorted(tong.items()):
        print(f"  {phong:<12}{tien:>12,} đồng".replace(",", "."))
    print(f"  {'Cộng':<12}{sum(tong.values()):>12,} đồng".replace(",", "."))
    with open("dong_can_sua.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([["Dòng trong file", "Mã NV",
                                  "Giá trị Số tiền"]] + can_sua)
    if can_sua:
        print(f"CHƯA CHỐT SỐ: {len(can_sua)} dòng sai dạng số tiền, "
              "chưa được cộng:")
        for so_dong, ma, gia_tri in can_sua:
            print(f"  dòng {so_dong:>2}  {ma}  giá trị {gia_tri!r}")
        print("Đã ghi danh sách vào dong_can_sua.csv")


if __name__ == "__main__":
    main()
