"""Các giả định tính lãi lỗ. Đây là số GIẢ ĐỊNH của demo, không phải biểu phí thật.

Hãy thay bằng số trong bảng đối soát và hợp đồng thật của shop bạn.
"""
# Phí sàn ước tính, tính trên số tiền khách trả (sau khi trừ voucher của shop)
PHI_CO_DINH = 0.08      # phí cố định
PHI_DICH_VU = 0.04      # phí dịch vụ
PHI_THANH_TOAN = 0.03   # phí thanh toán
TY_LE_PHI = PHI_CO_DINH + PHI_DICH_VU + PHI_THANH_TOAN

# Đơn trả hàng: shop mất phí vận chuyển đã chịu, cộng thêm phí gửi trả
PHI_TRA_HANG = 20_000
