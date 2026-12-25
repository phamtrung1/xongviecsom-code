# Mức phí VÍ DỤ của một shop giả định, KHÔNG phải biểu phí của sàn nào.
# Hãy thay bằng phí ghi trong hợp đồng, trang quản lý shop, bảng đối soát.

# Phí theo kênh bán: hoa hồng (% trên tiền hàng sau giảm giá),
# phí thanh toán (% trên tiền khách trả), phí cố định mỗi đơn (đồng)
PHI_KENH = {
    "Sàn Cam": {"hoa_hong": "0.09", "thanh_toan": "0.05", "co_dinh": 3_000},
    "Sàn Xanh": {"hoa_hong": "0.07", "thanh_toan": "0.04", "co_dinh": 1_000},
    "Website": {"hoa_hong": "0", "thanh_toan": "0.012", "co_dinh": 0},
}

BAO_BI = 3_500        # hộp, băng keo, giấy chống sốc cho mỗi đơn (đồng)

# Đơn hoàn: không có doanh thu, không tính phí sàn, hàng nhập lại kho
# nên không mất giá vốn; shop chịu phí ship chiều đi + phí hoàn chiều về
PHI_HOAN_THEO_SHIP = "1.0"   # phí hoàn = 100% phí ship chiều đi

# Đơn đã hủy trước khi giao: bỏ qua, không tính vào lợi nhuận
