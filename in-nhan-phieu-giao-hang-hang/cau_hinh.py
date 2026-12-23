"""Cấu hình của shop: sửa ở đây, không cần đụng vào phần vẽ nhãn."""
SHOP = "Tiệm Gốm Mộc An (tên giả định)"
SDT_SHOP = "0900 000 000 (số giả định)"
GHI_CHU_CO_DINH = "HÀNG GỐM DỄ VỠ, XIN NHẸ TAY"

# Tên cột trong file xuất đơn của bạn -> tên dùng trong code
COT = {"Mã đơn": "ma", "Người nhận": "ten", "Số điện thoại": "sdt",
       "Địa chỉ": "dia_chi", "Sản phẩm": "sp", "SL": "sl",
       "Đơn giá": "gia", "Thanh toán": "tt", "Ghi chú": "ghi_chu"}

PHI_SHIP = 30_000              # phí giao hàng thu của khách (ví dụ)
MIEN_PHI_TU = 500_000          # tiền hàng từ mức này thì miễn phí giao

KHO_NHAN = (105, 148)          # A6 đứng, đơn vị mm
CO_CHU_DIA_CHI = (12, 8)       # cỡ chữ địa chỉ: lớn nhất, nhỏ nhất
DONG_DIA_CHI_TOI_DA = 2        # khung địa chỉ chứa tối đa 2 dòng
