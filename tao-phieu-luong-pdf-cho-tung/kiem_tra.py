"""Mở lại các PDF bằng pypdf: thử không mật khẩu, sai, đúng, mật khẩu chủ."""
from pathlib import Path

from pypdf import PasswordType, PdfReader

from phieu_luong import MAT_KHAU_CHU, doc_bang_luong

_, mat_khau = doc_bang_luong("bang_luong_T11_2026.xlsx")
cac_file = sorted(Path("phieu_luong_T11").glob("*.pdf"))
da_ma_hoa = sum(PdfReader(f).is_encrypted for f in cac_file)
print(f"{len(cac_file)} file PDF, {da_ma_hoa} file đã mã hóa")

f = cac_file[0]
ma = f.name.split("_")[0]
print(f"Thử mở {f.name}:")
for mo_ta, pw in [("sai mật khẩu", "000000"),
                  ("đúng mật khẩu", mat_khau[ma]),
                  ("mật khẩu chủ", MAT_KHAU_CHU)]:
    doc = PdfReader(f)
    kq = PasswordType(doc.decrypt(pw)).name
    print(f"  {mo_ta:<14} -> {kq}")

doc = PdfReader(f)
doc.decrypt(mat_khau[ma])
chu = doc.pages[0].extract_text()
print("Chữ đọc lại sau khi nhập đúng mật khẩu:")
for dong in chu.splitlines():
    if dong.startswith(("PHIẾU", "Họ tên", "Ngày công", "THỰC")):
        print("  " + dong)
