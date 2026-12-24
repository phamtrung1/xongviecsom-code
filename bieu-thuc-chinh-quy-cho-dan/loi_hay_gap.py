"""Bốn lỗi regex hay gặp nhất, mỗi lỗi chạy thật bản sai và bản đúng."""
import re
import unicodedata

print("1) Quên \\ trước dấu chấm: dấu . khớp với MỌI ký tự")
o = "a@gmail.com, b@gmailxcom"
print(f"   sai : {re.findall(r'\w+@gmail.com', o)}")
print(f"   đúng: {re.findall(r'\w+@gmail\.com', o)}")

print("2) .* tham lam: nuốt từ mã đầu tới chữ số cuối cùng")
o = "Gộp DH123456 và DH654321 giao chung"
print(f"   sai : {re.findall(r'DH.*\d', o)}")
print(f"   đúng: {re.findall(r'DH\d{6}', o)}")

print("3) Quên chữ r trước chuỗi mẫu: \\b thành ký tự xóa lùi")
o = "Đơn DH123456"
print(f"   sai : {re.findall('\bDH', o)}   (dài {len('\b')} ký tự)")
print(f"   đúng: {re.findall(r'\bDH', o)} (dài {len(r'\b')} ký tự)")

print("4) [a-z] không có chữ tiếng Việt có dấu")
o = "Khách báo hủy đơn"
print(f"   sai : {re.findall(r'[a-z]+', o)}")
print(f"   đúng: {re.findall(r'\w+', o)}")

print("5) Cùng chữ 'hủy' nhưng khác mã Unicode (NFD, kiểu dấu cũ)")
for ten, o in [("chép từ web (NFD)", unicodedata.normalize("NFD", "hủy")),
               ("kiểu dấu cũ 'huỷ'", "huỷ")]:
    tim = bool(re.search("hủy", o))
    sau = bool(re.search("h(?:ủy|uỷ)", unicodedata.normalize("NFC", o)))
    print(f"   {ten:<18} {len(o)} ký tự | tìm 'hủy': {tim} | "
          f"NFC + h(ủy|uỷ): {sau}")
