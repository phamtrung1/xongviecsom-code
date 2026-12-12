"""Bản 1: tổng hợp công tác phí theo phòng ban, CHƯA xử lý lỗi."""
import csv
import sys

from tien import doc_so_tien


def tong_hop(duong_dan):
    tong = {}
    with open(duong_dan, encoding="utf-8") as f:
        for dong in csv.DictReader(f):
            so_tien = doc_so_tien(dong["Số tiền"])
            phong = dong["Phòng ban"]
            tong[phong] = tong.get(phong, 0) + so_tien
    return tong


if __name__ == "__main__":
    ket_qua = tong_hop(sys.argv[1])
    for phong, tien in sorted(ket_qua.items()):
        print(f"{phong:<12}{tien:>12,} đồng".replace(",", "."))
