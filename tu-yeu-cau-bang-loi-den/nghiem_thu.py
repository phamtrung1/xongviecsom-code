"""Nghiệm thu một phiên bản code: chạy 10 trường hợp mẫu trong phiếu yêu cầu,
rồi kiểm tra chéo trên toàn bộ file thật. Có lỗi thì thoát mã 1.
Cách chạy: python nghiem_thu.py ban_3"""
import importlib
import json
import sys

import pandas as pd

from phieu_yeu_cau import NGAY_BAO_CAO, TRUONG_HOP

ten_ban = sys.argv[1]
ban = importlib.import_module(ten_ban)
ngay_bc = pd.to_datetime(NGAY_BAO_CAO, format="%d/%m/%Y")
tien = lambda x: "-" if x is None else f"{x:,.0f}".replace(",", ".")

# 1) Trường hợp mẫu: mỗi trường hợp là một bảng tí hon 1 khoản tạm ứng
ket_qua = []
print(f"NGHIỆM THU {ten_ban}.py — ngày báo cáo {NGAY_BAO_CAO}")
for i, (ten, (ngay, so, han), hoan, mong) in enumerate(TRUONG_HOP, 1):
    ma = f"TH-{i:02d}"
    tu = pd.DataFrame([[ma, ngay, "NV001", "Người mẫu", "Mẫu", "Mẫu", so, han]],
                      columns=["Mã TU", "Ngày tạm ứng", "Mã NV", "Họ tên",
                               "Phòng", "Nội dung", "Số tiền", "Hạn hoàn ứng"])
    hu = pd.DataFrame([[m or ma, n, s] for m, n, s in hoan],
                      columns=["Mã TU", "Ngày hoàn ứng", "Số tiền hoàn"])
    hu = hu.astype(str)
    ra = ban.xu_ly(tu, hu, ngay_bc)
    r = ra[ra["Mã TU"].str.strip().str.upper() == ma].iloc[0]
    thuc = (r["Trạng thái"], None, None)
    if r["Trạng thái"] != "Cần xem":
        thuc = (r["Trạng thái"], int(r["Còn phải hoàn"]),
                int(r["Số ngày quá hạn"]))
    dat = thuc == mong
    ket_qua.append({"ten": ten, "dat": dat})
    print(f"  {'ĐẠT ' if dat else 'SAI '} {i:02d} {ten}")
    if not dat:
        for nhan, (tt, con, ngay) in [("ra ", thuc), ("cần", mong)]:
            print(f"       {nhan}: {tt}, còn {tien(con)}, quá "
                  f"{'-' if ngay is None else ngay} ngày")
so_dat = sum(k["dat"] for k in ket_qua)
print(f"Trường hợp mẫu: {so_dat}/{len(ket_qua)} đạt")

# 2) Kiểm tra chéo trên file thật, tính độc lập với code đang nghiệm thu
tu = pd.read_csv("du_lieu/tam_ung.csv", dtype=str, keep_default_na=False)
hu = pd.read_csv("du_lieu/hoan_ung.csv", dtype=str, keep_default_na=False)
ra = ban.xu_ly(tu, hu, ngay_bc)
khoan = ra[ra["Mã TU"].str.strip().str.upper().isin(
    tu["Mã TU"].str.strip().str.upper())]
tong_hu = hu["Số tiền hoàn"].str.replace(".", "").astype(int).sum()
tong_ghi = ra["Đã hoàn"].sum()
kiem = [("Không mất khoản nào", len(khoan) == len(tu),
         f"{len(tu)} khoản vào, {len(khoan)} khoản ra"),
        ("Tổng hoàn ứng khớp", tong_ghi == tong_hu,
         f"file {tien(tong_hu)}, code ghi {tien(tong_ghi)}")]
print("Kiểm tra chéo trên file thật:")
for ten, dat, chi_tiet in kiem:
    print(f"  {'ĐẠT ' if dat else 'SAI '} {ten}: {chi_tiet}")

json.dump(ket_qua, open(f"ket_qua_{ten_ban}.json", "w", encoding="utf-8"),
          ensure_ascii=False)
tat_ca = so_dat == len(ket_qua) and all(k[1] for k in kiem)
print("KẾT LUẬN:", "ĐẠT, có thể dùng" if tat_ca else "CHƯA ĐẠT, gửi lại "
      "các trường hợp SAI cho AI kèm kết quả mong đợi")
sys.exit(0 if tat_ca else 1)
