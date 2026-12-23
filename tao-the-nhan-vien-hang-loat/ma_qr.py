"""Tạo mã QR bằng Python thuần (chế độ byte, mức sửa lỗi M, phiên bản 1–6).

Viết theo cấu trúc của tiêu chuẩn ISO/IEC 18004, chỉ để demo chạy được
khi không cài thêm thư viện. Dùng thật thì nên dùng thư viện qrcode/segno.
"""
from PIL import Image

EC_MOI_KHOI = [0, 10, 16, 26, 18, 24, 16]   # mức M, phiên bản 1..6
SO_KHOI = [0, 1, 1, 1, 2, 2, 4]


def tong_byte(v):                       # số byte chứa được trong ma trận
    o = (16 * v + 128) * v + 64
    if v >= 2:
        o -= 25                         # 1 ô căn chỉnh 5 x 5 (v2..v6)
    return o // 8


def byte_du_lieu(v):
    return tong_byte(v) - EC_MOI_KHOI[v] * SO_KHOI[v]


# ---------- Reed–Solomon trên GF(256), đa thức 0x11D
def nhan(x, y):
    z = 0
    for i in reversed(range(8)):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def byte_sua_loi(du_lieu, n):
    uoc = [0] * (n - 1) + [1]
    goc = 1
    for _ in range(n):
        for j in range(n):
            uoc[j] = nhan(uoc[j], goc)
            if j + 1 < n:
                uoc[j] ^= uoc[j + 1]
        goc = nhan(goc, 2)
    du = [0] * n
    for b in du_lieu:
        f = b ^ du.pop(0)
        du.append(0)
        for i, c in enumerate(uoc):
            du[i] ^= nhan(c, f)
    return du


# ---------- Khung cố định: 3 ô định vị, vạch thời gian, ô căn chỉnh
def khung(v):
    n = 4 * v + 17
    m = [[False] * n for _ in range(n)]
    co_dinh = [[False] * n for _ in range(n)]

    def dat(x, y, den):
        if 0 <= x < n and 0 <= y < n:
            m[y][x], co_dinh[y][x] = den, True

    for i in range(n):
        dat(6, i, i % 2 == 0)
        dat(i, 6, i % 2 == 0)
    for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                dat(cx + dx, cy + dy, max(abs(dx), abs(dy)) not in (2, 4))
    if v >= 2:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                dat(n - 7 + dx, n - 7 + dy, max(abs(dx), abs(dy)) != 1)
    dat_dinh_dang(m, co_dinh, 0)        # giữ chỗ, ghi thật sau khi chọn mặt nạ
    return m, co_dinh


def bit_dinh_dang(mat_na):              # mức M = 00
    d = mat_na
    r = d
    for _ in range(10):
        r = (r << 1) ^ ((r >> 9) * 0x537)
    return (d << 10 | r) ^ 0x5412


def vi_tri_dinh_dang(n):
    """15 cặp vị trí (bản 1, bản 2) của 15 bit định dạng, dạng (x, y)."""
    a = [(8, i) for i in range(6)] + [(8, 7), (8, 8), (7, 8)]
    a += [(14 - i, 8) for i in range(9, 15)]
    b = [(n - 1 - i, 8) for i in range(8)]
    b += [(8, n - 15 + i) for i in range(8, 15)]
    return list(zip(a, b))


def dat_dinh_dang(m, co_dinh, mat_na):
    n = len(m)
    bits = bit_dinh_dang(mat_na)
    for i, cap in enumerate(vi_tri_dinh_dang(n)):
        for x, y in cap:
            m[y][x], co_dinh[y][x] = (bits >> i) & 1 == 1, True
    m[n - 8][8], co_dinh[n - 8][8] = True, True     # ô tối cố định


def thu_tu_o(co_dinh):
    """Thứ tự đặt bit: từng cặp cột từ phải sang, đi lên rồi đi xuống."""
    n = len(co_dinh)
    phai = n - 1
    while phai >= 1:
        if phai == 6:
            phai = 5
        len_tren = ((phai + 1) & 2) == 0
        for k in range(n):
            y = n - 1 - k if len_tren else k
            for x in (phai, phai - 1):
                if not co_dinh[y][x]:
                    yield x, y
        phai -= 2


MAT_NA = [
    lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0,
    lambda x, y: x % 3 == 0, lambda x, y: (x + y) % 3 == 0,
    lambda x, y: (x // 3 + y // 2) % 2 == 0,
    lambda x, y: x * y % 2 + x * y % 3 == 0,
    lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
    lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0,
]


def diem_phat(m):                       # rút gọn: chuỗi dài, khối 2x2, cân bằng
    n, p = len(m), 0
    for hang in m + [list(c) for c in zip(*m)]:
        dai = 1
        for a, b in zip(hang, hang[1:] + [None]):
            if a == b:
                dai += 1
            else:
                p += dai - 2 if dai >= 5 else 0
                dai = 1
    for y in range(n - 1):
        for x in range(n - 1):
            if m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                p += 3
    den = sum(map(sum, m))
    return p + abs(den * 20 - n * n * 10) // (n * n) * 10


def tao_qr(noi_dung: str):
    """Trả về (ma trận True/False, phiên bản). Báo lỗi nếu quá dài."""
    du_lieu = noi_dung.encode("utf-8")
    v = next((v for v in range(1, 7)
              if 4 + 8 + 8 * len(du_lieu) <= byte_du_lieu(v) * 8), None)
    if v is None:
        raise ValueError(f"Nội dung {len(du_lieu)} byte, quá dài cho QR")
    bits = "0100" + f"{len(du_lieu):08b}" + "".join(f"{b:08b}" for b in du_lieu)
    can = byte_du_lieu(v) * 8
    bits += "0" * min(4, can - len(bits))
    bits += "0" * (-len(bits) % 8)
    cw = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    cw += [0xEC, 0x11] * ((byte_du_lieu(v) - len(cw)) // 2 + 1)
    cw = cw[:byte_du_lieu(v)]
    # chia khối, thêm byte sửa lỗi, xen kẽ các khối
    k, ec = SO_KHOI[v], EC_MOI_KHOI[v]
    dai = len(cw) // k
    khoi = [cw[i * dai:(i + 1) * dai] for i in range(k)]
    sua = [byte_sua_loi(b, ec) for b in khoi]
    chuoi = [b[i] for i in range(dai) for b in khoi]
    chuoi += [s[i] for i in range(ec) for s in sua]
    # đặt bit, thử 8 mặt nạ, giữ mặt nạ có điểm phạt thấp nhất
    tot = None
    for so in range(8):
        m, co_dinh = khung(v)
        for i, (x, y) in enumerate(thu_tu_o(co_dinh)):
            bit = (chuoi[i >> 3] >> (7 - (i & 7))) & 1 if i < len(chuoi) * 8 else 0
            m[y][x] = bool(bit) ^ MAT_NA[so](x, y)
        dat_dinh_dang(m, co_dinh, so)
        d = diem_phat(m)
        if tot is None or d < tot[0]:
            tot = (d, m)
    return tot[1], v


def anh_qr(ma_tran, o_px=8, vien=4) -> Image.Image:
    """Vẽ ma trận ra ảnh đen trắng, chừa vùng trắng 4 ô quanh mã."""
    n = len(ma_tran)
    anh = Image.new("L", (n + 2 * vien, n + 2 * vien), 255)
    for y, hang in enumerate(ma_tran):
        for x, den in enumerate(hang):
            if den:
                anh.putpixel((x + vien, y + vien), 0)
    return anh.resize((anh.width * o_px, anh.height * o_px), Image.NEAREST)
