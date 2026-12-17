"""Phiếu yêu cầu: biến một câu yêu cầu bằng lời thành đề bài đủ rõ để giao
cho trợ lý AI viết code. Các trường hợp mẫu ở cuối cũng là bài nghiệm thu."""

YEU_CAU_BANG_LOI = ("Em lọc giúp chị các khoản tạm ứng quá hạn mà chưa hoàn "
                    "ứng, theo từng phòng, để chị nhắc nhé.")

DAU_VAO = {
    "tam_ung.csv": "Mã TU, Ngày tạm ứng, Mã NV, Họ tên, Phòng, Nội dung, "
                   "Số tiền, Hạn hoàn ứng (có thể trống)",
    "hoan_ung.csv": "Mã TU, Ngày hoàn ứng, Số tiền hoàn (một khoản có thể "
                    "hoàn nhiều lần)",
}

CAU_HOI = [  # hỏi lại người giao việc TRƯỚC khi nhờ AI viết code
    ("Quá hạn tính từ khi nào?", "Cột Hạn hoàn ứng; trống thì +30 ngày"),
    ("Đúng ngày hạn thì sao?", "Vẫn trong hạn, hôm sau mới quá hạn"),
    ("Tính đến ngày nào?", "Ngày báo cáo nhập vào, không lấy hôm nay"),
    ("Hoàn một phần thì sao?", "Chưa xong, báo số tiền còn lại"),
    ("Hoàn vượt, số tiền gõ chữ?", "Không tự sửa, đưa vào Cần xem"),
    ("Kết quả cần gì?", "Excel: tổng theo phòng, chi tiết, Cần xem"),
]

QUY_TAC = [
    "Hạn = cột Hạn hoàn ứng, trống thì ngày tạm ứng + 30 ngày",
    "Đã hoàn = CỘNG mọi lần hoàn của cùng một Mã TU",
    "Mã TU so khớp sau khi bỏ dấu cách thừa, đổi sang chữ hoa",
    "Còn phải hoàn = Số tiền - Đã hoàn",
    "Quá hạn khi còn phải hoàn > 0 và ngày báo cáo SAU ngày hạn",
    "Số tiền không đọc được, hoàn vượt, mã TU lạ: Cần xem",
    "Không được bỏ dòng nào: số khoản vào = số khoản ra",
]

NGAY_BAO_CAO = "15/12/2026"

# Mỗi trường hợp: (tên, (ngày TU, số tiền, hạn riêng), [(mã TU khi hoàn,
# ngày hoàn, số tiền hoàn)], (trạng thái, còn phải hoàn, số ngày quá hạn))
# None trong mã TU khi hoàn = dùng đúng mã của khoản đó.
TRUONG_HOP = [
    ("Chưa hoàn, quá 30 ngày", ("01/11/2026", "5.000.000", ""), [],
     ("Quá hạn", 5_000_000, 14)),
    ("Hoàn đủ một lần", ("05/10/2026", "3.000.000", ""),
     [(None, "20/10/2026", "3.000.000")], ("Đã xong", 0, 0)),
    ("Hoàn một phần", ("20/10/2026", "3.000.000", ""),
     [(None, "05/11/2026", "2.000.000")], ("Quá hạn", 1_000_000, 26)),
    ("Hoàn chia 2 lần, đủ tiền", ("25/10/2026", "4.000.000", ""),
     [(None, "01/11/2026", "1.500.000"), (None, "10/11/2026", "2.500.000")],
     ("Đã xong", 0, 0)),
    ("Có hạn riêng 31/12", ("20/10/2026", "8.000.000", "31/12/2026"), [],
     ("Trong hạn", 8_000_000, 0)),
    ("Mới tạm ứng 14 ngày", ("01/12/2026", "2.000.000", ""), [],
     ("Trong hạn", 2_000_000, 0)),
    ("Hoàn vượt số tạm ứng", ("10/11/2026", "1.000.000", ""),
     [(None, "15/11/2026", "1.200.000")], ("Cần xem", None, None)),
    ("Số tiền gõ bằng chữ", ("10/11/2026", "3,5 triệu", ""), [],
     ("Cần xem", None, None)),
    ("Mã TU gõ chữ thường", ("15/10/2026", "6.000.000", ""),
     [(" th-09", "30/10/2026", "6.000.000")], ("Đã xong", 0, 0)),
    ("Đúng ngày hạn", ("15/11/2026", "2.500.000", ""), [],
     ("Trong hạn", 2_500_000, 0)),
]


def viet_phieu():
    dong = ["YÊU CẦU (bằng lời): " + YEU_CAU_BANG_LOI, "", "ĐẦU VÀO:"]
    dong += [f"- {k}: {v}" for k, v in DAU_VAO.items()]
    dong += ["", "ĐÃ HỎI LẠI VÀ THỐNG NHẤT:"]
    dong += [f"- {h} {t}" for h, t in CAU_HOI]
    dong += ["", "QUY TẮC:"] + [f"{i}. {q}" for i, q in enumerate(QUY_TAC, 1)]
    dong += ["", f"TRƯỜNG HỢP MẪU (ngày báo cáo {NGAY_BAO_CAO}):"]
    for i, (ten, tu, hu, md) in enumerate(TRUONG_HOP, 1):
        dong.append(f"{i:02d}. {ten}: {tu} hoàn {hu or 'không'} -> {md}")
    dong += ["", "YÊU CẦU VỀ CODE: Python + pandas; một hàm xu_ly(tam_ung, "
             "hoan_ung, ngay_bao_cao) trả về một bảng; không tự đoán khi "
             "dữ liệu lạ; giải thích từng bước bằng tiếng Việt."]
    return "\n".join(dong)


if __name__ == "__main__":
    phieu = viet_phieu()
    open("phieu_yeu_cau.txt", "w", encoding="utf-8").write(phieu)
    print(f"Yêu cầu bằng lời : 1 câu, {len(YEU_CAU_BANG_LOI.split())} từ")
    print(f"Phiếu yêu cầu    : {len(phieu.split())} từ, ghi ra phieu_yeu_cau.txt")
    print(f"  {len(DAU_VAO)} file đầu vào, {len(CAU_HOI)} câu hỏi đã làm rõ,"
          f" {len(QUY_TAC)} quy tắc, {len(TRUONG_HOP)} trường hợp mẫu")
    print("Câu hỏi đã làm rõ với người giao việc:")
    for h, t in CAU_HOI:
        print(f"  - {h:<27}{t}")
