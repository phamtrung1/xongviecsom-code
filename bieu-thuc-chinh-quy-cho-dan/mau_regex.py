"""Các mẫu regex dùng trong video: tách mã đơn, mã số thuế, số điện thoại,
email từ một ô ghi chú tiếng Việt. Mỗi mẫu một dòng, cần sửa thì sửa ở đây."""
import re
import unicodedata

# Mã đơn: DH + 6 chữ số. Nhận cả dh123456, DH-123456, DH 123456
MA_DON = re.compile(r"\bDH[ -]?(\d{6})\b", re.IGNORECASE)
# Mã số thuế: chữ MST, rồi 10 chữ số, có thể thêm -001 (chi nhánh)
MST = re.compile(r"\bMST\s*:?\s*(\d{10}(?:-\d{3})?)", re.IGNORECASE)
# Số điện thoại: mở đầu bằng +84, 84 hoặc 0, sau đó đúng 9 chữ số;
# trước mỗi chữ số được có 1 dấu cách, dấu chấm hoặc gạch ngang
SDT = re.compile(r"(?<!\d)(?:\+84|84|0)(?:[ .-]?\d){9}(?!\d)")
DAU_SO_DI_DONG = ("03", "05", "07", "08", "09")
# Email: tên @ tên miền có ít nhất một dấu chấm. re.ASCII: \w chỉ còn
# a-z, A-Z, 0-9 và gạch dưới, không nhận chữ có dấu
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", re.ASCII)
# Từ "hủy", cả kiểu đặt dấu cũ "huỷ"; dùng sau khi chuẩn hóa NFC
HUY = re.compile(r"\bh(?:ủy|uỷ)\b", re.IGNORECASE)
# Dãy từ 9 chữ số trở lên còn sót lại: số 11 số cũ, số bàn, số lạ...
DAY_SO = re.compile(r"\d(?:[ .-]?\d){8,}")


def chuan_hoa_sdt(chuoi):
    so = re.sub(r"\D", "", chuoi)            # \D: ký tự không phải chữ số
    if so.startswith("84"):
        so = "0" + so[2:]
    return so


def khong_trung(ds):
    return list(dict.fromkeys(ds))           # bỏ trùng, giữ thứ tự


def tach(ghi_chu):
    van_ban = unicodedata.normalize("NFC", str(ghi_chu))
    con_lai = van_ban
    # Thứ tự quan trọng: MST, email, mã đơn rồi mới tới số điện thoại
    mst = MST.findall(con_lai)
    con_lai = MST.sub(" ", con_lai)
    email = [e.lower() for e in EMAIL.findall(con_lai)]
    con_lai = EMAIL.sub(" ", con_lai)
    ma = ["DH" + so for so in MA_DON.findall(con_lai)]
    con_lai = MA_DON.sub(" ", con_lai)
    sdt, so_la = [], []
    for chuoi in SDT.findall(con_lai):
        so = chuan_hoa_sdt(chuoi)
        (sdt if so[:2] in DAU_SO_DI_DONG else so_la).append(so)
    con_lai = SDT.sub(" ", con_lai)

    van_de = []
    if so_la:
        van_de.append("Số lạ: " + ", ".join(khong_trung(so_la)))
    sot = DAY_SO.findall(con_lai)
    if sot:
        van_de.append("Dãy số chưa nhận ra: " + ", ".join(sot))
    if not sdt and not email:
        van_de.append("Không có SĐT, email")
    return {"Mã đơn": ", ".join(khong_trung(ma)),
            "SĐT": ", ".join(khong_trung(sdt)),
            "Email": ", ".join(khong_trung(email)),
            "MST": ", ".join(khong_trung(mst)),
            "Hủy": "có" if HUY.search(van_ban) else "",
            "Cần kiểm tra": "; ".join(van_de)}
