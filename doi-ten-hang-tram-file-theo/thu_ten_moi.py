"""Thử các hàm tạo tên mới với những ô khó, trước khi chạy trên cả thư mục."""
import unicodedata

from ten_file import ma_loai, tao_ten_moi, viet_lien

print("1) Họ tên -> phần tên trong file")
for ho_ten in ["Trần Thị Mỹ Lệ", "  đỗ   đức  ANH ", "Lê Thị Hoa/Bình",
               "Nguyễn Văn Đạt (KT)"]:
    print(f"   {ho_ten!r:<26} -> {viet_lien(ho_ten)}")

nfc = unicodedata.normalize("NFC", "Lệ")
nfd = unicodedata.normalize("NFD", "Lệ")
print("2) Cùng chữ 'Lệ' nhưng gõ theo 2 chuẩn Unicode (NFC, NFD)")
print(f"   số ký tự: {len(nfc)} và {len(nfd)} · Python so sánh bằng: {nfc == nfd}")
print(f"   sau hàm viết liền: {viet_lien(nfc)} và {viet_lien(nfd)}"
      f" · bằng: {viet_lien(nfc) == viet_lien(nfd)}")

print("3) Loại giấy tờ -> mã ngắn")
for loai in ["Hợp đồng lao động", "hop dong lao dong", "HĐLĐ", "Khám sức khoẻ",
             "Giấy xác nhận cư trú"]:
    print(f"   {loai!r:<24} -> {ma_loai(loai)}")

print("4) Ghép tên mới đầy đủ")
for dong in [("NV0153", "Trần Thị Mỹ Lệ", "Căn cước", ".JPG"),
             (" nv0153 ", "Trần Thị Mỹ Lệ", "CCCD", ".jpg"),
             (None, "Phạm Thu Hà", "Lý lịch", ".pdf"),
             ("NV0207", "Phạm Thu Hà", "Giấy xác nhận cư trú", ".pdf")]:
    moi, loi = tao_ten_moi(*dong)
    print(f"   {str(dong[0]):<8} {dong[2]:<20} -> {moi or 'LỖI: ' + loi}")
