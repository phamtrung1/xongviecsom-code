"""Quy tắc phát hiện dữ liệu nhạy cảm. Chỉ là VÍ DỤ, hãy sửa theo dữ liệu của bạn."""
import re

# Cột bị coi là nhạy cảm theo TÊN cột (không cần đọc nội dung)
COT_NHAY_CAM = {
    "cccd": "CCCD",
    "số tài khoản": "Số tài khoản",
    "mã số thuế": "Mã số thuế",
}

# Theo NỘI DUNG ô. Quy tắc có từ khóa đứng trước thì xét trước, nhóm "v" là phần giá trị.
QUY_TAC = [
    ("Mật khẩu / khóa API", r"(?i:mật khẩu)[:\s]{0,3}(?P<v>(?![\[:])[^\s,;]+)|(?P<k>sk-[A-Za-z0-9]{12,})"),
    ("Mã số thuế", r"(?i:mst|mã số thuế)\D{0,3}(?P<v>\d{10}(?:-\d{3})?)"),
    ("Số tài khoản", r"(?i:stk|tài khoản)\D{0,3}(?P<v>\d{9,16})"),
    ("CCCD", r"(?<!\d)(?P<v>0\d{11})(?!\d)"),
    ("Email", r"(?P<v>[\w.+-]+@[\w-]+(?:\.[\w-]+)+)"),
    ("Số điện thoại", r"(?<![\d+])(?P<v>(?:\+84|0)[ .]?[35789](?:[ .]?\d){8})(?!\d)"),
]
LOAI = [ten for ten, _ in QUY_TAC]

# Gợi ý tên người đi sau chức danh (chỉ là phỏng đoán, không đầy đủ)
TEN_CO_CHUC_DANH = re.compile(
    r"\b(?i:anh|chị|ông|bà|cô|chú)\s+(?P<v>[A-ZÀ-Ỹ][a-zà-ỹ]+(?:\s+[A-ZÀ-Ỹ][a-zà-ỹ]+)?)")


def quet_o(van_ban: str) -> list[tuple[str, int, int]]:
    """Trả về danh sách (loại, vị trí đầu, vị trí cuối) của phần cần che trong một ô."""
    ket_qua, da_dung = [], []
    for loai, mau in QUY_TAC:
        for m in re.finditer(mau, van_ban):
            nhom = "v" if m.group("v") else "k"
            a, b = m.span(nhom)
            if any(a < y and x < b for x, y in da_dung):
                continue  # đã được quy tắc có từ khóa lấy rồi
            da_dung.append((a, b))
            ket_qua.append((loai, a, b))
    return sorted(ket_qua, key=lambda t: t[1])


def loai_theo_ten_cot(ten_cot: str):
    t = ten_cot.lower()
    return next((loai for k, loai in COT_NHAY_CAM.items() if k in t), None)


def quet_bang(df) -> list[dict]:
    """Quét cả bảng: trả về từng phát hiện kèm dòng, cột, cách phát hiện."""
    ds = []
    for cot in df.columns:
        theo_cot = loai_theo_ten_cot(cot)
        for i, v in df[cot].items():
            if not str(v).strip():
                continue
            if theo_cot:
                ds.append({"dong": i, "cot": cot, "loai": theo_cot,
                           "cach": "theo tên cột", "a": 0, "b": len(str(v))})
                continue
            for loai, a, b in quet_o(str(v)):
                ds.append({"dong": i, "cot": cot, "loai": loai,
                           "cach": "theo nội dung", "a": a, "b": b})
    return ds
