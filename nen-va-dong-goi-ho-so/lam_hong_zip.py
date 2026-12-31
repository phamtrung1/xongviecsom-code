"""Giả lập sự cố: một file ZIP bị hỏng giữa chừng (ví dụ chép sang USB
bị rút ra sớm, tải lên mạng bị đứt). Ghi đè vài byte ở giữa file."""
from pathlib import Path

from cau_hinh import THU_MUC_RA

p = sorted(Path(THU_MUC_RA).glob("KH003_*.zip"))[0]
du_lieu = bytearray(p.read_bytes())
giua = len(du_lieu) // 2
du_lieu[giua:giua + 16] = b"\x00" * 16
p.write_bytes(bytes(du_lieu))
print(f"Đã làm hỏng 16 byte ở giữa {p.name}")
so_byte = f"{len(du_lieu):,}".replace(",", ".")
print(f"  (dung lượng vẫn là {so_byte} byte, nhìn bên ngoài không khác gì)")
