"""Ghi lịch ca ra Excel bằng openpyxl: tô màu theo ca, cố định tiêu đề."""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from luat import THU, cac_ngay, loai_ngay
from quy_dinh import CA, NAM, NGHI_GIUA_HAI_CA, THANG, TOI_DA_NGAY_LIEN_TIEP

MAU = {"S": "FFF2CC", "C": "DDEBF7", "Đ": "1F3864", "P": "D9D9D9"}
NEN = {"lễ": "F4B084", "cuối tuần": "FCE4D6", "thường": "E2EFDA"}
GIUA = Alignment(horizontal="center", vertical="center", wrap_text=True)


def to(o, mau, chu_trang=False):
    o.fill = PatternFill("solid", fgColor=mau)
    o.font = Font(bold=chu_trang, color="FFFFFF" if chu_trang else "000000")
    o.alignment = GIUA


def ghi_excel(lich, nv, nghi, tk):
    wb = Workbook()
    ws = wb.active
    ws.title = "Lịch tháng"
    ngays = cac_ngay()
    ws.append(["Mã NV", "Họ tên"] + [f"{n.day}\n{THU[n.weekday()]}"
                                     for n in ngays] + ["Tổng", "Đêm"])
    for c, n in enumerate(ngays, start=3):
        to(ws.cell(1, c), NEN[loai_ngay(n)])
    for m in nv:
        o_ca = [lich.get((m, n)) or ("P" if (m, n) in nghi else "")
                for n in ngays]
        ws.append([m, nv[m]["Họ tên"]] + o_ca + [tk[m]["Tổng"], tk[m]["Đ"]])
        for c, gt in enumerate(o_ca, start=3):
            if gt:
                to(ws.cell(ws.max_row, c), MAU[gt], chu_trang=gt == "Đ")
    ws.row_dimensions[1].height = 32
    ws.column_dimensions["B"].width = 18
    for c in range(3, len(ngays) + 3):
        ws.column_dimensions[get_column_letter(c)].width = 4.5
    ws.freeze_panes = "C2"                       # giữ tiêu đề và tên người

    tn = wb.create_sheet("Theo ngày")
    tn.append(["Ngày", "Thứ", "Loại ngày"] + [CA[c][0] for c in CA])
    for n in ngays:
        tn.append([n.strftime("%d/%m/%Y"), THU[n.weekday()], loai_ngay(n)] + [
            ", ".join(nv[m]["Họ tên"] for m in nv if lich.get((m, n)) == ca)
            for ca in CA])

    cb = wb.create_sheet("Công bằng")
    cot = ["Tổng", "S", "C", "Đ", "Cuối tuần", "Lễ"]
    cb.append(["Mã NV", "Họ tên", "Tổng ca", "Sáng", "Chiều", "Đêm",
               "Cuối tuần", "Ngày lễ", "Ngày xin nghỉ"])
    for m in nv:
        so_nghi = sum(1 for (x, _) in nghi if x == m)
        cb.append([m, nv[m]["Họ tên"]] + [tk[m][k] for k in cot] + [so_nghi])

    gc = wb.create_sheet("Ghi chú")
    gc.append(["Mục", "Giá trị"])
    for ma, (ten, bd, kt) in CA.items():
        gc.append([f"Ca {ten} ({ma})", f"{bd}–{kt}"])
    gc.append(["Nghỉ tối thiểu giữa hai ca", f"{NGHI_GIUA_HAI_CA} giờ"])
    gc.append(["Làm tối đa liên tiếp", f"{TOI_DA_NGAY_LIEN_TIEP} ngày"])
    gc.append(["P", "Ngày đã duyệt xin nghỉ"])
    gc.append(["Lưu ý", "Quy định mẫu của cửa hàng giả định, dữ liệu giả lập"])

    for sh in (tn, cb, gc):
        for o in sh[1]:
            o.font = Font(bold=True, color="FFFFFF")
            o.fill = PatternFill("solid", fgColor="1F6F54")
        for c in range(1, sh.max_column + 1):
            sh.column_dimensions[get_column_letter(c)].width = 16
        sh.freeze_panes = "A2"
    ten_file = f"lich_ca_T{THANG:02d}_{NAM}.xlsx"
    wb.save(ten_file)
    return ten_file
