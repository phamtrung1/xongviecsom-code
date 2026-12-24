"""Thử bộ mẫu regex với các ô ghi chú khó, mỗi ô có sẵn đáp án đúng."""
import csv
import unicodedata

from mau_regex import tach

CA_KHO = [  # (ô ghi chú, trường cần xem, đáp án đúng)
    ("SĐT 0912.345.678", "SĐT", "0912345678"),
    ("Zalo +84 912 345 678", "SĐT", "0912345678"),
    ("gọi 84987654321 nhé", "SĐT", "0987654321"),
    ("0912345678 hoặc 0912-345-678", "SĐT", "0912345678"),
    ("MST 0312345678, gọi 0909 111 222", "SĐT", "0909111222"),
    ("mail thao0912345678@gmail.com", "SĐT", ""),
    ("số cũ 0168 912 3456", "SĐT", ""),
    ("số 0612 345 678 sai đầu số", "Cần kiểm tra",
     "Số lạ: 0612345678; Không có SĐT, email"),
    ("gửi về Lan.Tran@Gmail.com.", "Email", "lan.tran@gmail.com"),
    ("báo giá (a.b@xaydunghoaan.vn)", "Email", "a.b@xaydunghoaan.vn"),
    ("đơn dh123456 và DH-654321", "Mã đơn", "DH123456, DH654321"),
    ("mã DH1234567 gõ thừa số", "Mã đơn", ""),
    ("MST: 0101234567-001", "MST", "0101234567-001"),
    ("Khách báo HUỶ đơn", "Hủy", "có"),
    ("hủy (chép từ web)", "Hủy", "có"),
    ("chuyển 125.000.000đ", "Cần kiểm tra", "Dãy số chưa nhận ra: "
     "125.000.000; Không có SĐT, email"),
]
# ô thứ 15 được chép ở dạng NFD (chữ và dấu tách rời), như khi copy từ web
CA_KHO[14] = (unicodedata.normalize("NFD", CA_KHO[14][0]),) + CA_KHO[14][1:]

dung, dong = 0, []
for o, truong, dap_an in CA_KHO:
    ra = tach(o)[truong]
    dat = ra == dap_an
    dung += dat
    o_in = unicodedata.normalize("NFC", o)
    print(f"{'ĐÚNG' if dat else 'SAI '}  {o_in[:32]:<33}{truong[:12]:<13}"
          f"{ra[:26]}")
    dong.append([o_in, truong, ra or "(không có)"])
print(f"Kết quả: đúng {dung}/{len(CA_KHO)} ca khó")
with open("ca_kho.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Ô ghi chú", "Trường", "Kết quả tách"])
    w.writerows([dong[i] for i in (1, 4, 5, 6, 8, 11, 13)])
