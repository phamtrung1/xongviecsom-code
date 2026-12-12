"""Đọc lỗi Python thành tiếng Việt dễ hiểu: lỗi gì, ở đâu, Python nói gì,
nên làm gì. Dùng: from doc_loi import in_loi_de_hieu"""
import linecache
import textwrap
import traceback
from pathlib import Path

THU_MUC = Path(__file__).resolve().parent      # thư mục code của mình

NGHIA = {  # tên lỗi: (nghĩa là gì, nên làm gì)
    "SyntaxError": ("Sai cú pháp, Python không hiểu câu lệnh",
                    "Xem dòng được chỉ và dòng ngay trên: thiếu :, ngoặc?"),
    "IndentationError": ("Thụt lề sai",
                         "Sau dòng có dấu : phải thụt vào, đều nhau"),
    "NameError": ("Dùng một tên chưa được tạo",
                  "Soát lỗi gõ tên biến, hoặc biến tạo ở dòng phía dưới"),
    "AttributeError": ("Kiểu dữ liệu này không có thao tác đó",
                       "Kiểm tra biến đang là chuỗi, số hay danh sách"),
    "TypeError": ("Trộn hai kiểu dữ liệu không đi cùng nhau",
                  "Đổi về cùng kiểu: str() cho chữ, int() cho số"),
    "ValueError": ("Đúng kiểu nhưng giá trị sai dạng",
                   "In ra giá trị gây lỗi: có chữ, khoảng trắng, đơn vị?"),
    "KeyError": ("Không tìm thấy khóa hoặc tên cột",
                 "So tên cột trong code với dòng tiêu đề của file"),
    "IndexError": ("Vị trí vượt quá độ dài danh sách",
                   "Python đếm từ 0: 3 phần tử là vị trí 0, 1, 2"),
    "ZeroDivisionError": ("Chia cho 0",
                          "Kiểm tra mẫu số trước khi chia"),
    "FileNotFoundError": ("Không thấy file ở đường dẫn này",
                          "Soát tên file, đuôi file, thư mục đang chạy lệnh"),
    "ModuleNotFoundError": ("Chưa cài thư viện hoặc gõ sai tên",
                            "Soát tên; pip install trong đúng môi trường ảo"),
    "UnicodeDecodeError": ("File không lưu theo bảng mã đang khai báo",
                           "Lưu lại dạng CSV UTF-8, hoặc khai đúng encoding"),
    "PermissionError": ("Không có quyền mở hoặc ghi file",
                        "File đang mở ở chương trình khác? Đóng rồi chạy lại"),
}


def tra_nghia(loi):
    """Tìm nghĩa theo tên lỗi; lỗi con dùng nghĩa của lỗi cha gần nhất."""
    for lop in type(loi).__mro__:
        if lop.__name__ in NGHIA:
            return NGHIA[lop.__name__]
    return ("Lỗi chưa có trong bảng tra", "Đọc dòng cuối của Traceback")


def in_loi_de_hieu(loi):
    ten = type(loi).__name__
    nghia, goi_y = tra_nghia(loi)
    khung = traceback.extract_tb(loi.__traceback__)
    cua_minh = [k for k in khung if Path(k.filename).parent == THU_MUC]
    noi = (cua_minh or khung)[-1]                  # khung cuối trong code mình
    ham = "phần chính" if noi.name == "<module>" else f"hàm {noi.name}"
    print(f"LỖI {ten}: {nghia}")
    print(f"  Ở đâu     : file {Path(noi.filename).name}, dòng {noi.lineno}, {ham}")
    for so in range(max(1, noi.lineno - 2), noi.lineno + 1):
        dau = "→" if so == noi.lineno else " "
        print(f"   {dau}{so:>3} | {linecache.getline(noi.filename, so).rstrip()}")
    noi_dung = loi.args[0] if isinstance(loi, KeyError) else str(loi)
    for i, doan in enumerate(textwrap.wrap(str(noi_dung), 62)):
        print(("  Python nói: " if i == 0 else " " * 14) + doan)
    print(f"  Nên làm   : {goi_y}")
