"""Biểu phí MẪU của hai sàn GIẢ ĐỊNH (Sàn A, Sàn B) và chi phí của shop.

Đây KHÔNG phải biểu phí thật của sàn nào. Hãy thay bằng biểu phí hiện hành
trong trang dành cho người bán của bạn, và hỏi kế toán về phần thuế.
"""
from decimal import Decimal as D

SAN = {
    "Sàn A": {
        "phi_phan_tram": {                  # tính trên giá bán mỗi sản phẩm
            "Hoa hồng sàn": D("0.09"),
            "Phí thanh toán": D("0.05"),
            "Phí dịch vụ": D("0.04"),
        },
        "tran_phi": {"Phí dịch vụ": 40_000},     # tối đa mỗi sản phẩm
        "phi_co_dinh": {"Phí xử lý đơn": 3_000},  # mỗi đơn hàng
    },
    "Sàn B": {
        "phi_phan_tram": {
            "Hoa hồng sàn": D("0.12"),
            "Phí thanh toán": D("0.04"),
        },
        "tran_phi": {},
        "phi_co_dinh": {},
    },
}
THUE_KHAU_TRU = D("0.015")           # ví dụ: phần sàn khấu trừ trên giá bán
CHI_PHI_SHOP = {"Đóng gói": 5_000}   # chi phí của shop cho mỗi đơn hàng
BIEN_MAC_DINH = D("0.20")            # biên lợi nhuận mong muốn / giá bán
LAM_TRON = 1_000                     # làm tròn LÊN tới bội số này (đồng)
