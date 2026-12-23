"""Nhét càng nhiều chữ vào QR, mã càng dày ô và càng khó quét khi in nhỏ."""
import json

from ma_qr import tao_qr

THE_RONG_MM = 19.6                 # cạnh QR trên thẻ (232 px ở 300 dpi)
thu = [
    ("Chỉ mã NV", "HONGLAM:NV0001"),
    ("+ họ tên", "HONGLAM:NV0001|Nguyễn Thị Hồng Nhung"),
    ("+ bộ phận", "HONGLAM:NV0001|Nguyễn Thị Hồng Nhung|Phòng Kế toán"),
    ("+ email", "HONGLAM:NV0001|Nguyễn Thị Hồng Nhung|Phòng Kế toán|"
                "nhung.nt@honglam.example"),
]
print(f"{'Nội dung QR':<12}{'ký tự':>6}{'byte':>6}{'phiên bản':>11}"
      f"{'số ô':>9}{'mm/ô':>7}")
bars = []
for nhan, nd in thu:
    ma_tran, v = tao_qr(nd)
    n = len(ma_tran)
    o_mm = THE_RONG_MM / (n + 8)
    print(f"{nhan:<12}{len(nd):>6}{len(nd.encode()):>6}{v:>11}"
          f"{f'{n}x{n}':>9}{o_mm:>7.2f}".replace(".", ","))
    bars.append({"label": nhan, "value": n})
json.dump(bars, open("kich_thuoc_qr.json", "w", encoding="utf-8"),
          ensure_ascii=False)
print("Chữ có dấu tốn 2–3 byte: 'Nguyễn' 6 ký tự =",
      len("Nguyễn".encode()), "byte")
try:
    tao_qr("x" * 120)
except ValueError as e:
    print("Thử 120 ký tự:", e)
