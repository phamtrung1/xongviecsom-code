"""In số kiểu Việt Nam: 1234567.8 -> 1.234.567,8"""


def so(x, le=0):
    s = f"{x:,.{le}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def trieu(x, le=1):                  # đồng -> triệu đồng
    return so(x / 1e6, le)
