"""Đọc ngược mã QR từ ảnh thẻ để tự kiểm tra (chỉ cho QR do demo tạo:
ảnh thẳng, không nghiêng, không nhiễu). Không thay được quét bằng điện thoại."""
from PIL import Image

from ma_qr import (EC_MOI_KHOI, MAT_NA, SO_KHOI, bit_dinh_dang, khung, nhan,
                   thu_tu_o, tong_byte, vi_tri_dinh_dang)


def doc_qr(anh: Image.Image) -> str:
    xam = anh.convert("L")
    den = xam.point(lambda p: 255 if p < 128 else 0)
    trai, tren, phai, duoi = den.getbbox()          # khung các ô đen
    # ô định vị góc trên trái rộng 7 ô -> suy ra cỡ một ô
    x = trai
    while xam.getpixel((x, tren)) < 128:
        x += 1
    o_px = (x - trai) / 7
    n = round((phai - trai) / o_px)
    v = (n - 17) // 4
    if (n - 17) % 4 or not 1 <= v <= 6:
        raise ValueError(f"không nhận ra kích thước QR ({n} ô)")
    m = [[xam.getpixel((int(trai + (c + .5) * o_px),
                        int(tren + (h + .5) * o_px))) < 128
          for c in range(n)] for h in range(n)]
    # 15 bit định dạng -> mặt nạ (chỉ hỗ trợ mức sửa lỗi M)
    bits = sum(m[y][x] << i for i, ((x, y), _) in
               enumerate(vi_tri_dinh_dang(n)))
    mat_na = next((k for k in range(8) if bit_dinh_dang(k) == bits), None)
    if mat_na is None:
        raise ValueError("bit định dạng không khớp mức M")
    _, co_dinh = khung(v)
    chuoi = [0] * tong_byte(v)
    for i, (x, y) in enumerate(thu_tu_o(co_dinh)):
        if i < len(chuoi) * 8:
            bit = m[y][x] ^ MAT_NA[mat_na](x, y)
            chuoi[i >> 3] |= bit << (7 - (i & 7))
    # tách khối, kiểm tra mã sửa lỗi Reed–Solomon (hội chứng phải bằng 0)
    k, ec = SO_KHOI[v], EC_MOI_KHOI[v]
    dai = tong_byte(v) // k - ec
    khoi = [[chuoi[j * k + b] for j in range(dai)] +
            [chuoi[k * dai + j * k + b] for j in range(ec)] for b in range(k)]
    for b in khoi:
        a = 1
        for _ in range(ec):
            s = 0
            for c in b:
                s = nhan(s, a) ^ c
            if s:
                raise ValueError("mã sửa lỗi không khớp")
            a = nhan(a, 2)
    du_lieu = [c for b in khoi for c in b[:dai]]
    if du_lieu[0] >> 4 != 0b0100:
        raise ValueError("không phải chế độ byte")
    dai_nd = ((du_lieu[0] & 15) << 4) | (du_lieu[1] >> 4)
    bytes_nd = [((du_lieu[1 + i] & 15) << 4) | (du_lieu[2 + i] >> 4)
                for i in range(dai_nd)]
    return bytes(bytes_nd).decode("utf-8")
