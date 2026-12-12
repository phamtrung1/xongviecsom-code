"""In số kiểu Việt Nam: 1.250.000 và 12,5%."""


def so(x):                       # 1250000 -> 1.250.000
    return f"{int(round(x)):,}".replace(",", ".")


def trieu(x):                    # 1250000 -> 1,3 (triệu đồng)
    s = f"{x / 1e6:,.1f}"
    return s.replace(",", " ").replace(".", ",").replace(" ", ".")


def phan_tram(r):                # 1.343 -> 134,3%
    return f"{r * 100:.1f}".replace(".", ",") + "%"


def co_dau(x, dang=so):          # luôn hiện dấu + hoặc -
    return ("+" if x > 0 else "-" if x < 0 else "") + dang(abs(x))
