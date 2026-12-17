"""Quy tắc làm sạch danh sách khách hàng nhận hóa đơn.
Viết bằng lời TRƯỚC, kèm ví dụ, rồi mới nhờ AI viết code.
File này vừa để người đọc, vừa để code làm sạch và code kiểm tra dùng chung."""

COT = ["Dòng", "Người nhập", "Tên đơn vị", "MST", "Email nhận HĐ", "Tỉnh/TP"]
COT_SO_SANH = ["Tên đơn vị", "MST", "Email nhận HĐ", "Tỉnh/TP"]

QUY_TAC = [
    "R1. Mọi ô chữ: bỏ khoảng trắng đầu, cuối; gộp nhiều khoảng trắng thành một.",
    "R2. Tên đơn vị: 'Cty', 'CTY', 'Công Ty' ở đầu tên đổi thành 'Công ty'; "
    "'CP' ngay sau đó đổi thành 'Cổ phần'. Không đổi hoa thường phần còn lại.",
    "R3. MST: bỏ dấu cách, dấu chấm; 13 số liền thì thêm '-' sau số thứ 10. "
    "Hợp lệ khi đúng 10 số, hoặc 10 số-3 số. Sai thì đưa vào Cần xem.",
    "R4. Email: bỏ khoảng trắng hai đầu, đổi về chữ thường. Không đúng dạng "
    "ten@mien.duoi thì đưa vào Cần xem, không tự sửa.",
    "R5. Tỉnh/TP: quy về 5 tên trong danh mục theo bảng tên gọi khác. Ô trống "
    "hoặc viết tắt mơ hồ (như 'ĐN') thì đưa vào Cần xem, không đoán.",
    "R6. Trùng: dòng giống hệt nhau sau khi làm sạch thì bỏ, giữ dòng đầu. "
    "Cùng MST mà khác thông tin thì đưa cả nhóm vào Cần xem.",
]

DANH_MUC_TINH = ["Hà Nội", "TP. Hồ Chí Minh", "Hải Phòng", "Đà Nẵng", "Cần Thơ"]
TEN_GOI_KHAC = {  # khóa viết thường; 'đn' cố ý KHÔNG có (Đà Nẵng hay Đồng Nai?)
    "hà nội": "Hà Nội", "ha noi": "Hà Nội", "hn": "Hà Nội",
    "tp. hồ chí minh": "TP. Hồ Chí Minh", "hồ chí minh": "TP. Hồ Chí Minh",
    "tp hcm": "TP. Hồ Chí Minh", "tp.hcm": "TP. Hồ Chí Minh",
    "hcm": "TP. Hồ Chí Minh", "sài gòn": "TP. Hồ Chí Minh",
    "hải phòng": "Hải Phòng", "hai phong": "Hải Phòng", "hp": "Hải Phòng",
    "đà nẵng": "Đà Nẵng", "da nang": "Đà Nẵng",
    "cần thơ": "Cần Thơ", "can tho": "Cần Thơ",
}
MAU_MST = r"\d{10}(-\d{3})?"
MAU_EMAIL = r"[a-z0-9._-]+@[a-z0-9-]+(\.[a-z0-9-]+)+"

# Ví dụ viết tay cho từng quy tắc: (quy tắc, hàm, đầu vào, kết quả mong muốn)
# None nghĩa là "không tự sửa, đưa vào Cần xem".
VI_DU = [
    ("R1", "chuan_chu", "  Minh   Long ", "Minh Long"),
    ("R2", "chuan_ten", "Cty TNHH Hải Đăng", "Công ty TNHH Hải Đăng"),
    ("R2", "chuan_ten", "CTY CP Sao Mai", "Công ty Cổ phần Sao Mai"),
    ("R3", "chuan_mst", "0109 876 543", "0109876543"),
    ("R3", "chuan_mst", "0312.345.678", "0312345678"),
    ("R3", "chuan_mst", "0109876543002", "0109876543-002"),
    ("R3", "chuan_mst", "010987654", None),
    ("R3", "chuan_mst", "01098765431", None),
    ("R4", "chuan_email", " KeToan@SaoMai.vn ", "ketoan@saomai.vn"),
    ("R4", "chuan_email", "ketoan@saomai,vn", None),
    ("R5", "chuan_tinh", "Sài Gòn", "TP. Hồ Chí Minh"),
    ("R5", "chuan_tinh", "hn", "Hà Nội"),
    ("R5", "chuan_tinh", "ĐN", None),
    ("R5", "chuan_tinh", "", None),
]
