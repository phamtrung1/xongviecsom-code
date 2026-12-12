"""Khóa sắp xếp theo bảng chữ cái tiếng Việt (bản đơn giản).
So chữ cái trước (a ă â b c d đ e ê ...), dấu thanh so sau."""
import unicodedata

CHU = "aăâbcdđeêghiklmnoôơpqrstuưvxy"
# thứ tự dấu thanh: không dấu, huyền, hỏi, ngã, sắc, nặng
THANH = "̣̀̉̃́"
MU = "̛̆̂"          # dấu mũ của ă, â, ê, ô, ơ, ư


def khoa(chuoi):
    chu, thanh = [], []
    for c in unicodedata.normalize("NFD", chuoi.lower()):
        if c in THANH:
            thanh[-1] = str(THANH.index(c) + 1)
        elif c in MU and chu:
            chu[-1] = unicodedata.normalize("NFC", chu[-1] + c)
        else:
            chu.append(c)
            thanh.append("0")
    hang = "".join(chr(0x30 + CHU.index(c) + 1) if c in CHU else "0"
                   for c in chu)
    return hang + "!" + "".join(thanh)


def khoa_theo_ten(ho_ten):
    """'Nguyễn Thị Ánh' -> so tên 'Ánh' trước, rồi mới đến họ, đệm."""
    *ho_dem, ten = ho_ten.split()
    return khoa(ten) + "!" + khoa(" ".join(ho_dem))
