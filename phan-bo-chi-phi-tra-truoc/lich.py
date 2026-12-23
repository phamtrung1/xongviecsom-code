"""Hàm lập lịch phân bổ: chia đều số tiền cho số tháng,
phần lẻ còn dư dồn vào tháng cuối để tổng luôn khớp từng đồng."""


def thang_so(thang, nam):
    """Tháng 3/2026 -> một số nguyên, để cộng trừ tháng cho dễ."""
    return nam * 12 + thang - 1


def ten_thang(so):
    """Số nguyên -> chữ 'mm/yyyy'."""
    return f"{so % 12 + 1:02d}/{so // 12}"


def tien(so):
    """1250000 -> '1.250.000' (dấu chấm ngăn cách hàng nghìn)."""
    return f"{so:,}".replace(",", ".")


def lich_phan_bo(so_tien, so_thang, thang_dau):
    """Trả về {tháng: số tiền}. Tổng các tháng đúng bằng so_tien."""
    moi_thang = so_tien // so_thang          # chia lấy phần nguyên
    lich = {thang_dau + i: moi_thang for i in range(so_thang)}
    lich[thang_dau + so_thang - 1] += so_tien - moi_thang * so_thang
    return lich


if __name__ == "__main__":
    print("So sánh: làm tròn rồi nhân lên, với hàm lịch phân bổ")
    for so_tien, n in [(25_000_000, 12), (10_000_000, 6), (47_300_000, 36)]:
        lam_tron = round(so_tien / n)
        cong = lam_tron * n
        lech = cong - so_tien
        print(f"{tien(so_tien)} đ / {n} tháng: làm tròn {tien(lam_tron)} "
              f"x {n} = {tien(cong)} ({'thừa' if lech > 0 else 'thiếu'} "
              f"{abs(lech)} đ)")
        lich = lich_phan_bo(so_tien, n, thang_so(1, 2026))
        cuoi = lich[max(lich)]
        print(f"  Hàm lịch: {n - 1} tháng x {tien(lich[min(lich)])} + "
              f"tháng cuối {tien(cuoi)} = {tien(sum(lich.values()))} đ")

    print("Khoản 18.000.000 đ, 12 tháng, bắt đầu 07/2025:")
    lich = lich_phan_bo(18_000_000, 12, thang_so(7, 2025))
    for nam in (2025, 2026):
        cac = [t for t in lich if t // 12 == nam]
        print(f"  Năm {nam}: {len(cac)} tháng, {ten_thang(min(cac))}–"
              f"{ten_thang(max(cac))}, cộng {tien(sum(lich[t] for t in cac))} đ")
