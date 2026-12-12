"""Dùng bộ công cụ cho cả 3 nguồn: chỉ khác phần cấu hình, không lặp code."""
import cong_cu_excel as cc

# (file, cột nhóm, cột tiền, tên sheet)
NGUON = [
    ("du_lieu/doanh_thu.csv", "Chi nhánh", "Doanh thu", "Doanh thu"),
    ("du_lieu/chi_phi.csv", "Phòng ban", "Số tiền", "Chi phí"),
    ("du_lieu/nhap_kho.csv", "Kho", "Thành tiền", "Nhập kho"),
]

cac_bang = {}
for duong_dan, cot_nhom, cot_tien, ten_sheet in NGUON:
    bang = cc.doc_bang(duong_dan, [cot_nhom, cot_tien])
    gop, bo_qua = cc.tong_hop(bang, cot_nhom, cot_tien)
    cac_bang[ten_sheet] = gop
    tong = int(gop["Tổng tiền"].sum())
    print(f"{ten_sheet:<10} tổng {cc.so_vn(tong):>12} đồng"
          f" | {len(bang)} dòng, bỏ qua {bo_qua}")

cc.ghi_excel(cac_bang, "bao_cao_3_nguon.xlsx")
print("Đã ghi bao_cao_3_nguon.xlsx:", ", ".join(cac_bang), "(3 sheet)")
