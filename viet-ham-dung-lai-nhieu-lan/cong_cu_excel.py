"""Bộ công cụ dùng lại: đọc file, đổi ô tiền, cộng theo nhóm, ghi Excel."""
import pandas as pd
from openpyxl.styles import Font, PatternFill

HAU_TO_TIEN = ("VNĐ", "VND", "đồng", "đ")


def tien_tu_chu(o):
    """Đổi '12.500.000 đ' thành số 12500000. Không đọc được: trả None."""
    s = str(o).strip()
    for hau_to in HAU_TO_TIEN:
        if s.lower().endswith(hau_to.lower()):
            s = s[: -len(hau_to)].strip()
            break
    s = s.replace(".", "")
    return int(s) if s.isdigit() else None


def doc_bang(duong_dan, cot_bat_buoc):
    """Đọc CSV, mọi cột là chữ. Thiếu cột bắt buộc thì dừng, nói rõ cột nào."""
    bang = pd.read_csv(duong_dan, dtype=str)
    thieu = [c for c in cot_bat_buoc if c not in bang.columns]
    if thieu:
        raise ValueError(f"{duong_dan} thiếu cột: {', '.join(thieu)}")
    return bang


def tong_hop(bang, cot_nhom, cot_tien):
    """Cộng tiền theo nhóm. Trả về (bảng tổng hợp, số dòng bị bỏ qua)."""
    so_tien = bang[cot_tien].map(tien_tu_chu)
    hop_le = so_tien.notna()
    gop = pd.DataFrame({cot_nhom: bang.loc[hop_le, cot_nhom],
                        "Tổng tiền": so_tien[hop_le].astype(int)})
    gop = gop.groupby(cot_nhom, as_index=False).sum()
    gop = gop.sort_values("Tổng tiền", ascending=False, ignore_index=True)
    return gop, int((~hop_le).sum())


def so_vn(n):
    """1250000 -> '1.250.000'"""
    return f"{n:,}".replace(",", ".")


def ghi_excel(cac_bang, duong_dan, cot_tien=2):
    """Mỗi bảng một sheet: tô tiêu đề, cố định dòng đầu, số có dấu chấm."""
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as w:
        for ten_sheet, bang in cac_bang.items():
            bang.to_excel(w, sheet_name=ten_sheet, index=False)
            ws = w.sheets[ten_sheet]
            ws.freeze_panes = "A2"
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = PatternFill("solid", fgColor="1F6F54")
            ws.column_dimensions["A"].width = 22
            ws.column_dimensions["B"].width = 18
            for dong in ws.iter_rows(min_row=2, min_col=cot_tien,
                                     max_col=cot_tien):
                dong[0].number_format = "#,##0"
