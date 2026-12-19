"""Quy định tính lương MẪU của một công ty giả định. Sửa theo công ty bạn."""
THANG = "11/2026"
NGAY_LAM_VIEC = [0, 1, 2, 3, 4]          # thứ Hai (0) đến thứ Sáu (4)
NGAY_LE = []                             # dạng "dd/mm/yyyy"; tháng 11: không có

AN_TRUA_MOT_NGAY = 35_000                # phụ cấp ăn trưa theo ngày đi làm
CHUYEN_CAN = 500_000                     # thưởng chuyên cần, đủ điều kiện mới có
CHUYEN_CAN_MUON_TOI_DA = 2               # đi muộn quá 2 lần thì không có
TY_LE_BH = {"BHXH": 0.08, "BHYT": 0.015, "BHTN": 0.01}   # phần người lao động

FILE_CONG = "du_lieu/bang_cong_T11_2026.xlsx"
FILE_HO_SO = "du_lieu/ho_so_luong.xlsx"
FILE_TAM_UNG = "du_lieu/tam_ung_T11_2026.csv"
COT_CONG = {"Mã NV": "ma_nv", "Họ tên": "ho_ten", "Ngày đi làm": "di_lam",
            "Nghỉ phép": "phep", "Nghỉ không lương": "khong_luong",
            "Lần đi muộn": "lan_muon"}
COT_HO_SO = {"Mã NV": "ma_nv", "Họ tên": "ho_ten_hs", "Phòng ban": "phong",
             "Lương chính": "luong_chinh", "Phụ cấp trách nhiệm": "trach_nhiem",
             "Phụ cấp xăng xe": "xang_xe", "Lương đóng BH": "luong_bh"}
