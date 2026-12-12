"""Các hàm dùng chung: chuẩn hóa chữ, tên file an toàn, ghi Excel gọn gàng."""
import re
import unicodedata
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from cau_hinh import CHI_NHANH

KY_TU_CAM = re.compile(r'[\\/:*?"<>|\[\]]+')


def so_vn(n):
    """1234567 -> '1.234.567' (dấu chấm phân cách hàng nghìn)."""
    return f"{int(n):,}".replace(",", ".")


def chuan_chu(o):
    """Đưa về Unicode dựng sẵn (NFC), bỏ dấu cách thừa ở đầu, cuối, giữa."""
    return " ".join(unicodedata.normalize("NFC", str(o)).split())


def ten_an_toan(ten, toi_da=80):
    """Đổi ký tự Windows và Excel cấm thành dấu gạch ngang, cắt độ dài."""
    s = KY_TU_CAM.sub("-", chuan_chu(ten)).strip(" .-")
    return s[:toi_da].rstrip(" .-") or "khong_ten"


def ten_sheet(ten):
    """Tên sheet Excel: tối đa 31 ký tự, không có ký tự cấm."""
    return ten_an_toan(ten, 31)


_KHOA_CN = {chuan_chu(t).casefold(): t for t in CHI_NHANH}


def chuan_hoa_chi_nhanh(cot):
    """Quy mọi cách gõ về tên chuẩn; tên lạ thì báo lỗi chứ không đoán."""
    def mot_o(o):
        khoa = chuan_chu(o).casefold()
        if khoa not in _KHOA_CN:
            raise ValueError(f"Chi nhánh lạ: {chuan_chu(o)!r}")
        return _KHOA_CN[khoa]
    return cot.map(mot_o)


def dinh_dang(ws, bang):
    """Tiêu đề đậm có nền màu, cố định dòng đầu, nút lọc, định dạng số."""
    nen = PatternFill("solid", start_color="1E6B52")
    for o in ws[1]:
        o.font = Font(bold=True, color="FFFFFF")
        o.fill = nen
        o.alignment = Alignment(vertical="center")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for i, ten in enumerate(bang.columns, 1):
        chu = get_column_letter(i)
        if ten == "Doanh thu":
            for o in ws[chu][1:]:
                o.number_format = "#,##0"
        if pd.api.types.is_datetime64_any_dtype(bang[ten]):
            ws.column_dimensions[chu].width = 13
        else:
            dai = max([len(str(ten))] + [len(str(v)) for v in bang[ten][:200]])
            ws.column_dimensions[chu].width = min(dai + 3, 40)


def ghi_excel(duong_dan, cac_bang):
    """Ghi một file Excel; mỗi phần tử của dict là một sheet."""
    duong_dan = Path(duong_dan)
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(duong_dan, engine="openpyxl",
                        datetime_format="DD/MM/YYYY") as w:
        for ten, bang in cac_bang.items():
            ten = ten_sheet(ten)
            bang.to_excel(w, sheet_name=ten, index=False)
            dinh_dang(w.sheets[ten], bang)
