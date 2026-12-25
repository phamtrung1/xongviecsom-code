"""Đọc bảng giá và yêu cầu báo giá, làm sạch mã hàng, gom và tính tiền."""
from collections import defaultdict
from datetime import timedelta

from openpyxl import load_workbook

from cau_hinh import (CHIET_KHAU, COT_GIA, HIEU_LUC_NGAY, MIEN_PHI_GIAO_TU,
                      PHI_GIAO)


def dinh_dang(so):
    """1250000 -> '1.250.000' (dấu chấm ngăn cách hàng nghìn)."""
    return f"{so:,}".replace(",", ".")


def chuan_hoa_ma(ma):
    """' co-03', 'CO-03 ', 'Co-03', 'CO 03' -> 'CO-03'."""
    return str(ma or "").strip().upper().replace(" ", "-")


def so_nguyen(gia_tri, ten):
    """Nhận 185000, 185000.0 hoặc chữ '185.000'; từ chối mọi thứ khác."""
    if isinstance(gia_tri, str) and gia_tri.strip().replace(".", "").isdigit():
        gia_tri = int(gia_tri.strip().replace(".", ""))
    if isinstance(gia_tri, float) and gia_tri.is_integer():
        gia_tri = int(gia_tri)
    if type(gia_tri) is not int or gia_tri <= 0:
        raise ValueError(f"{ten} không hợp lệ: {gia_tri!r}")
    return gia_tri


def doc_bang(duong_dan, cot):
    """Đọc sheet đầu tiên thành danh sách dict, tìm cột theo TÊN."""
    ws = load_workbook(duong_dan, data_only=True).worksheets[0]
    tieu_de, *cac_dong = ws.iter_rows(values_only=True)
    thieu = [ten for ten in cot.values() if ten not in tieu_de]
    if thieu:
        raise SystemExit(f"Lỗi: {duong_dan} thiếu cột {', '.join(thieu)}\n"
                         f"Cột đang có: {', '.join(map(str, tieu_de))}\n"
                         "Cách sửa: đổi lại tên cột trong file Excel, "
                         "hoặc khai tên mới trong cau_hinh.py")
    vi_tri = {khoa: tieu_de.index(ten) for khoa, ten in cot.items()}
    return [{khoa: d[i] for khoa, i in vi_tri.items()}
            for d in cac_dong if any(d)]


def doc_bang_gia(duong_dan):
    """Trả về bảng giá dạng {mã đã chuẩn hóa: sản phẩm} và số giá dạng chữ."""
    bang_gia, gia_dang_chu = {}, 0
    for sp in doc_bang(duong_dan, COT_GIA):
        gia_dang_chu += isinstance(sp["gia"], str)
        sp["gia"] = so_nguyen(sp["gia"], f"giá của {sp['ma']}")
        sp["ma"] = chuan_hoa_ma(sp["ma"])
        bang_gia[sp["ma"]] = sp
    return bang_gia, gia_dang_chu


def gom_bao_gia(dong_yeu_cau, bang_gia):
    """Gom các dòng theo mã báo giá; báo giá có vấn đề thì giữ lại."""
    nhom = defaultdict(list)
    for d in dong_yeu_cau:
        nhom[d["so"]].append(d)
    hop_le, giu_lai, ma_da_sua = [], [], 0
    for so, cac_dong in nhom.items():
        bg = {k: cac_dong[0][k] for k in ("so", "ngay", "khach", "noi_giao")}
        bg["dong"], loi = [], []
        for d in cac_dong:
            ma = chuan_hoa_ma(d["ma"])
            ma_da_sua += ma != d["ma"]
            sp = bang_gia.get(ma)
            if sp is None:
                loi.append(f"mã {d['ma']!r} không có trong bảng giá")
                continue
            if sp["tinh_trang"] != "Còn hàng":
                loi.append(f"{ma} đang ghi '{sp['tinh_trang']}'")
                continue
            try:
                sl = so_nguyen(d["sl"], f"số lượng của {ma}")
            except ValueError as e:
                loi.append(str(e))
                continue
            bg["dong"].append({**sp, "sl": sl, "thanh_tien": sl * sp["gia"]})
        if loi:
            giu_lai.append((so, loi))
        else:
            hop_le.append(tinh_tien(bg))
    return hop_le, giu_lai, ma_da_sua


def tinh_tien(bg):
    """Tạm tính -> chiết khấu theo bậc -> phí giao -> tổng (đồng, số nguyên)."""
    tam_tinh = sum(d["thanh_tien"] for d in bg["dong"])
    pct = next((p for muc, p in CHIET_KHAU if tam_tinh >= muc), 0)
    chiet_khau = (tam_tinh * pct + 50) // 100        # làm tròn tới đồng
    sau_ck = tam_tinh - chiet_khau
    phi_giao = 0 if sau_ck >= MIEN_PHI_GIAO_TU else PHI_GIAO
    bg.update(tam_tinh=tam_tinh, pct=pct, chiet_khau=chiet_khau,
              phi_giao=phi_giao, tong=sau_ck + phi_giao,
              han=bg["ngay"] + timedelta(days=HIEU_LUC_NGAY))
    return bg
