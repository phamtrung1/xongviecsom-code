"""Thử hàm đọc số với những ô khó, trước khi chạy cả file."""
from chuyen_so import bang_chung, doc_so, tach_dau


def hien(so):
    """In số theo kiểu Việt: chấm hàng nghìn, phẩy thập phân."""
    if so is None:
        return "(trống)"
    s = f"{so.normalize():,f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


print("1) Mỗi ô tự cho biết quy ước nào?")
for o in ["1.250.000", "31,887,750.00", "12,5", "1250.75", "1.250", "25,000"]:
    bc = bang_chung(tach_dau(o)[1])
    print(f"  {o:<16}→ {bc or 'chưa rõ'}")

print("2) Đọc theo quy ước kiểu Việt (vn):")
for o in ["1.250.000 đ", chr(160) + "1.250.000" + chr(160), "1 250 000",
          "(350.000)", "-12,5", "1.25.000", "liên hệ", 1250000]:
    so, ly_do = doc_so(o, "vn")
    goc = repr(o) if isinstance(o, str) else f"{o} (ô số)"
    print(f"  {goc:<22}→ {hien(so):<11} {ly_do}")

print("3) Cùng một chữ, hai quy ước (in theo kiểu Việt):")
for o in ["1.250", "25,000"]:
    a, b = doc_so(o, "vn")[0], doc_so(o, "us")[0]
    print(f"  {o:<8} đọc kiểu vn → {hien(a):<7} đọc kiểu us → {hien(b)}")
print(f"  '1.250' khi chưa chọn quy ước → {doc_so('1.250', None)[1]}")
