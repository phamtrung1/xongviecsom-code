"""Thử từng hàm với vài ô khó trước khi chạy trên cả thư mục."""
from khop_cot import chuan_hoa_sdt, doc_tu_dien, khoa

tra = doc_tu_dien()
print("1) Hàm tạo khóa + tra từ điển:")
for ten in ["Số điện thoại", "SĐT KH", "So_DT", "Phone number",
            "Công nợ (VNĐ)", "SoTienNo", "Tỉnh/TP"]:
    k = khoa(ten)
    print(f"  {ten!r:<17} -> {k!r:<17} -> {tra.get(k, 'CHƯA CÓ')}")

print("2) Chuẩn hóa số điện thoại:")
for o in [912345678, "0912.345.678", "+84 912 345 678", "091 234 5678",
          2838123456, "091234567"]:
    so, hop_le = chuan_hoa_sdt(o)
    print(f"  {o!r:<19} -> {so:<12} {'hợp lệ' if hop_le else 'CẦN XEM'}")
