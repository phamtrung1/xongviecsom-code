"""BẢN GIẢ LẬP code kiểu AI hay viết cho yêu cầu:
"Tính doanh số tháng 11/2026 theo chi nhánh, liệt kê nhân viên đạt
thưởng (doanh số từ 150 triệu đồng trở lên). Chia thành các hàm nhỏ."
Mình tự viết lại để cài 5 lỗi hay gặp, không phải đầu ra của một công cụ
AI cụ thể. Code chạy êm, không báo lỗi nào."""
import pandas as pd

NGUONG_THUONG = 150_000_000


def doc_so_tien(cot):
    return pd.to_numeric(cot, errors="coerce")             # lỗi 1


def doc_ngay(cot):
    return pd.to_datetime(cot, format="mixed")             # lỗi 2


def chuan_chi_nhanh(cot):
    return cot.str.strip()                                 # lỗi 3


def du_thuong(doanh_so):
    return doanh_so > NGUONG_THUONG                        # lỗi 4


def ghep_ten(don, nv):
    return don.merge(nv, on="Mã NV", how="left")           # lỗi 5


def bao_cao(file_don="don_hang_T11.csv", file_nv="nhan_vien.csv"):
    df = pd.read_csv(file_don)
    nv = pd.read_csv(file_nv)
    df["Số tiền"] = doc_so_tien(df["Số tiền"])
    df["Ngày"] = doc_ngay(df["Ngày"])
    df["Chi nhánh"] = chuan_chi_nhanh(df["Chi nhánh"])
    t11 = df[(df["Ngày"].dt.month == 11) & (df["Ngày"].dt.year == 2026)]
    t11 = ghep_ten(t11, nv)
    theo_cn = t11.groupby("Chi nhánh")["Số tiền"].sum()
    theo_nv = t11.groupby(["Mã NV", "Họ tên"])["Số tiền"].sum()
    dat = theo_nv[theo_nv.map(du_thuong)]
    return theo_cn, theo_nv, dat
