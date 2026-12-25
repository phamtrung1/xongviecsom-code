"""Thông tin shop và quy định báo giá MẪU của một shop giả định.

Sửa file này cho khớp shop của bạn; các file còn lại không cần đụng tới.
"""
SHOP = {
    "ten": "GỐM MỘC AN",
    "mo_ta": "Gốm sứ gia dụng bán online · tên giả định",
    "lien_he": "Zalo 0900 000 000 (số minh họa) · gommocan.example",
}
# Chiết khấu theo tạm tính: (từ bao nhiêu đồng, giảm bao nhiêu %),
# xếp mức cao trước.
CHIET_KHAU = [(10_000_000, 8), (5_000_000, 5)]
PHI_GIAO = 35_000              # phí giao hàng mỗi đơn
MIEN_PHI_GIAO_TU = 3_000_000   # sau chiết khấu từ mức này thì miễn phí giao
HIEU_LUC_NGAY = 7              # báo giá có hiệu lực 7 ngày
MAU_CHINH = (31, 92, 110)      # xanh men lam: dải đầu trang, dòng tổng
MAU_NHAT = (233, 242, 244)     # nền dòng xen kẽ trong bảng

# Tên cột trong hai file Excel (tìm theo tên, không theo vị trí)
COT_GIA = {"ma": "Mã SP", "ten": "Tên sản phẩm", "dvt": "Đơn vị",
           "gia": "Giá bán lẻ", "tinh_trang": "Tình trạng"}
COT_YEU_CAU = {"so": "Mã báo giá", "ngay": "Ngày", "khach": "Khách hàng",
               "noi_giao": "Nơi giao", "ma": "Mã SP", "sl": "Số lượng"}
