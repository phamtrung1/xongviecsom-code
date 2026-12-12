"""Ghi báo cáo nhắc hạn ra Excel (4 sheet) và bản nháp thông báo từng phòng."""
from datetime import timedelta
from pathlib import Path

import pandas as pd
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import quy_dinh as qd
from doc_ngay import khong_dau

XANH = PatternFill("solid", fgColor="1F4E79")    # nền dòng tiêu đề
DO = PatternFill("solid", fgColor="F4B6B6")      # đã hết hạn
CAM = PatternFill("solid", fgColor="F8CBAD")     # hết hạn trong 30 ngày
VANG = PatternFill("solid", fgColor="FFE699")    # 31–60 ngày
TRONG = ["Người xử lý", "Kết quả"]               # cột để trống cho nhân sự


def bang_nhac(nhac):
    b = nhac.rename(columns={
        "muc": "Mức nhắc", "ma": "Mã NV", "ten": "Họ tên", "phong": "Phòng ban",
        "so_hd": "Số HĐ", "lan": "Lần ký XĐTH", "bat_dau": "Ngày bắt đầu",
        "ket_thuc": "Ngày kết thúc", "con": "Còn (ngày)",
        "ghi_chu": "Ghi chú"})
    b = b[["Mức nhắc", "Mã NV", "Họ tên", "Phòng ban", "Số HĐ",
           "Lần ký XĐTH", "Ngày bắt đầu", "Ngày kết thúc", "Còn (ngày)",
           "Ghi chú"]].copy()
    for c in TRONG:
        b[c] = ""
    return b


def bang_phong(nhac):
    thu_tu = [m for m in ["Đã hết hạn quá 30 ngày",
                          "Đã hết hạn, chưa có HĐ mới"]
              + [t for _, t in qd.MOC_NHAC] if m in set(nhac.muc)]
    b = pd.crosstab(nhac.phong, nhac.muc).reindex(columns=thu_tu)
    b["Tổng"] = b.sum(axis=1)
    b = b.sort_values("Tổng", ascending=False)
    return b.rename_axis(index="Phòng ban", columns=None).reset_index()


def ghi_bao_cao(tep, nhac, loi, chot, nguon):
    loi_xem = loi[["dong", "ma", "ten", "phong", "loai_goc", "van_de"]]
    loi_xem = loi_xem.set_axis(["Dòng trong file", "Mã NV", "Họ tên",
                                "Phòng ban", "Loại HĐ", "Vấn đề"], axis=1)
    ghi = pd.DataFrame({"Mục": [
        "Ngày chốt", "Nhắc các HĐ hết hạn đến", "File nguồn",
        "Cách chọn HĐ", "Bỏ qua", "Dữ liệu"], "Nội dung": [
        f"{chot:%d/%m/%Y}",
        f"{chot + timedelta(qd.MOC_NHAC[-1][0]):%d/%m/%Y}", nguon,
        "Mỗi người lấy HĐ có ngày bắt đầu mới nhất",
        "Người đã nghỉ việc; HĐ không xác định thời hạn",
        "Giả lập, tên người là tên giả"]})
    cac_sheet = {"Nhắc hạn": bang_nhac(nhac), "Theo phòng ban":
                 bang_phong(nhac), "Cần kiểm tra dữ liệu": loi_xem,
                 "Ghi chú": ghi}
    with pd.ExcelWriter(tep, engine="openpyxl") as xl:
        for ten, bang in cac_sheet.items():
            bang.to_excel(xl, sheet_name=ten, index=False)
            ws = xl.sheets[ten]
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for o in ws[1]:
                o.font = Font(bold=True, color="FFFFFF")
                o.fill = XANH
                o.alignment = Alignment(wrap_text=True, vertical="center")
            for i, cot in enumerate(bang.columns, 1):
                chu = get_column_letter(i)
                dai = max([len(str(v)) for v in bang[cot]] + [len(cot), 8])
                ws.column_dimensions[chu].width = min(dai + 2, 55)
                if cot.startswith("Ngày") and ten == "Nhắc hạn":
                    for o in ws[chu][1:]:
                        o.number_format = "DD/MM/YYYY"
        # Tô màu cả dòng theo cột "Còn (ngày)" (cột I)
        ws, n = xl.sheets["Nhắc hạn"], len(nhac) + 1
        vung = f"A2:L{n}"
        for cong_thuc, nen in [("$I2<0", DO), ("AND($I2>=0,$I2<=30)", CAM),
                               ("$I2>30", VANG)]:
            ws.conditional_formatting.add(vung, FormulaRule(
                formula=[cong_thuc], fill=nen, stopIfTrue=True))


def ghi_thong_bao(nhac, chot):
    thu_muc = Path("thong_bao")
    thu_muc.mkdir(exist_ok=True)
    han = chot + timedelta(qd.HAN_PHAN_HOI)
    for phong, nhom in nhac.groupby("phong"):
        dong = [f"Kính gửi: Trưởng phòng {phong}",
                f"Theo danh sách chốt ngày {chot:%d/%m/%Y}, phòng có "
                f"{len(nhom)} hợp đồng", "lao động cần xử lý:"]
        for r in nhom.itertuples():
            trang = (f"đã hết hạn {-r.con} ngày" if r.con < 0
                     else f"còn {r.con} ngày")
            dong.append(f"- {r.ma} {r.ten}: hết hạn {r.ket_thuc:%d/%m/%Y}"
                        f" ({trang})")
        dong += ["Đề nghị anh/chị cho ý kiến gia hạn hay không gia hạn",
                 f"trước ngày {han:%d/%m/%Y}.",
                 "Phòng Hành chính – Nhân sự",
                 "(Bản nháp do script tạo, kiểm tra lại trước khi gửi.)"]
        ten_tep = khong_dau(phong).replace(" ", "_").replace("–", "-")
        (thu_muc / f"{ten_tep}.txt").write_text("\n".join(dong) + "\n",
                                               encoding="utf-8")
    return nhac.phong.nunique()
