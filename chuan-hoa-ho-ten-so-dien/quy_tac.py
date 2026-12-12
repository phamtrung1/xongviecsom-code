"""Quy tắc chuẩn hóa: sửa ở đây cho khớp dữ liệu của bạn, không cần đụng code."""

# Họ tên
KIEU_DAU = "cu"                      # "cu": hòa, thủy  |  "moi": hoà, thuỷ
XUNG_HO = {"anh", "chị", "cô", "chú", "bác", "ông", "bà", "a", "c"}
HO_KEP = {"tôn nữ", "tôn thất", "âu dương"}        # họ gồm hai chữ

# Số điện thoại
DAU_SO_DI_DONG = ("03", "05", "07", "08", "09")    # di động: 10 số
DAU_SO_CO_DINH = "02"                              # cố định: 11 số
DOI_DAU_SO_CU = {                                  # đầu số 11 số cũ -> mới
    "0162": "032", "0163": "033", "0164": "034", "0165": "035",
    "0166": "036", "0167": "037", "0168": "038", "0169": "039",
    "0120": "070", "0121": "079", "0122": "077", "0126": "076",
    "0128": "078", "0123": "083", "0124": "084", "0125": "085",
    "0127": "081", "0129": "082", "0186": "056", "0188": "058",
    "0199": "059",
}

# Địa chỉ: khóa = chữ thường, không dấu, bỏ dấu cách và "tp", "tinh"
TINH_THANH = {
    "hcm": "TP. Hồ Chí Minh", "hochiminh": "TP. Hồ Chí Minh",
    "saigon": "TP. Hồ Chí Minh", "sg": "TP. Hồ Chí Minh",
    "hanoi": "Hà Nội", "hn": "Hà Nội",
    "danang": "Đà Nẵng", "cantho": "Cần Thơ", "haiphong": "Hải Phòng",
    "dongnai": "Đồng Nai", "khanhhoa": "Khánh Hòa",
}
VIET_TAT_MO_HO = {"dn": "Đà Nẵng hay Đồng Nai?"}   # không tự đoán
VIET_TAT = [                         # (mẫu ở đầu mỗi phần địa chỉ, thay bằng)
    (r"^(?:p|f|ph)\.?\s*(\d+)$", r"Phường \1"),     # P7, F.7 -> Phường 7
    (r"^q\.?\s*(\d+)$", r"Quận \1"),                # Q1, Q.1 -> Quận 1
    (r"^p\.\s*", "Phường "),
    (r"^q\.\s*", "Quận "),
    (r"^tx\.\s*", "Thị xã "),
    (r"^tt\.\s*", "Thị trấn "),
    (r"^h\.\s*", "Huyện "),
    (r"^x\.\s*", "Xã "),
]

# Cột trong file khách hàng
COT = {"ten": "Họ tên", "sdt": "Số điện thoại", "dia_chi": "Địa chỉ"}
