"""Bước 2: đổi người trong từng ca để san đều, luật cứng vẫn phải giữ nguyên."""
from luat import kiem_tra, thong_ke

TIEU_CHI = ["Tổng", "Đ", "Cuối tuần", "Lễ", "S", "C"]


def do_lech(lich, nv):
    """Tổng bình phương số ca: càng chia đều thì con số này càng nhỏ."""
    tk = thong_ke(lich, nv)
    return sum(tk[m][k] ** 2 for m in nv for k in TIEU_CHI)


def doi_cho(lich, nv, nghi):
    lich = dict(lich)
    so_lan, diem = 0, do_lech(lich, nv)
    co_cai_thien = True
    while co_cai_thien:
        co_cai_thien = False
        for (a, ngay), ca in sorted(lich.items()):
            if lich.get((a, ngay)) != ca:            # ô này vừa được đổi
                continue
            for b in nv:
                if (b, ngay) in lich:            # b phải đang nghỉ hôm đó
                    continue
                thu = dict(lich)
                del thu[(a, ngay)]
                thu[(b, ngay)] = ca              # b làm thay a
                if any(kiem_tra(thu, nv, nghi).values()):
                    continue                     # phạm luật: bỏ qua
                moi = do_lech(thu, nv)
                if moi < diem:
                    lich, diem = thu, moi
                    so_lan += 1
                    co_cai_thien = True
                    break
    return lich, so_lan
