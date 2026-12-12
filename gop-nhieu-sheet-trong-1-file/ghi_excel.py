"""Ghi bảng dữ liệu chuẩn và nhật ký gộp ra một file Excel MỚI."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

from quy_tac import TEN_HIEN

THU_TU = ["thang", "ngay", "so_phieu", "noi_dung", "bo_phan", "so_tien",
          "kiem_tra", "sheet_goc", "dong_goc"]


def ghi_ket_qua(du_lieu, nhat_ky, duong_dan):
    bang = du_lieu[THU_TU].rename(columns=TEN_HIEN)
    log = pd.DataFrame(nhat_ky, columns=["Sheet", "Kết quả", "Số dòng",
                                         "Ghi chú"])
    with pd.ExcelWriter(duong_dan, engine="openpyxl") as ghi:
        bang.to_excel(ghi, sheet_name="Dữ liệu chuẩn", index=False)
        log.to_excel(ghi, sheet_name="Nhật ký gộp", index=False)
        ws = ghi.sheets["Dữ liệu chuẩn"]
        # Định dạng thành Excel Table: có nút lọc, dùng ngay cho PivotTable
        vung = f"A1:{ws.cell(1, ws.max_column).column_letter}{ws.max_row}"
        bang_excel = Table(displayName="ChiPhi", ref=vung)
        bang_excel.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2",
                                                   showRowStripes=True)
        ws.add_table(bang_excel)
        ws.freeze_panes = "A2"
        for dong in ws.iter_rows(min_row=2):
            dong[1].number_format = "dd/mm/yyyy"
            dong[5].number_format = "#,##0"
        for o in ws[1]:
            ws.column_dimensions[o.column_letter].width = 16
        ws.column_dimensions["D"].width = 22
        log_ws = ghi.sheets["Nhật ký gộp"]
        for o in log_ws[1]:
            o.font = Font(bold=True)
            o.fill = PatternFill("solid", fgColor="DDEBF7")
        for chu, rong in zip("ABCD", [16, 10, 9, 34]):
            log_ws.column_dimensions[chu].width = rong
