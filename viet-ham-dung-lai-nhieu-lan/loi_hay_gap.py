"""Ba lỗi hay gặp khi mới viết hàm, mỗi lỗi chạy thật một lần."""
import pandas as pd

# 1) Quên return: hàm tính xong nhưng không trả gì
def them_phu_phi_sai(gia):
    gia * 1.05


print("1) quên return:", them_phu_phi_sai(1000000))


# 2) Hàm sửa luôn bảng của người gọi
def doi_tien_sai(bang):
    cot = bang["Doanh thu"].str.replace(" đ", "")
    bang["Doanh thu"] = cot.str.replace(".", "")
    return bang


bang = pd.read_csv("du_lieu/doanh_thu.csv", dtype=str)
truoc = bang.loc[0, "Doanh thu"]
doi_tien_sai(bang)
print(f"2) bảng gốc bị sửa: {truoc!r} -> {bang.loc[0, 'Doanh thu']!r}")


# 3) Giá trị mặc định là danh sách: dùng chung giữa các lần gọi
def ghi_loi_sai(dong, ds=[]):
    ds.append(dong)
    return ds


ghi_loi_sai("lỗi ở file A")
print("3) lần gọi thứ hai, file B có", len(ghi_loi_sai("lỗi ở file B")),
      "lỗi (đáng lẽ là 1)")


def ghi_loi_dung(dong, ds=None):
    ds = [] if ds is None else ds
    ds.append(dong)
    return ds


ghi_loi_dung("lỗi ở file A")
print("   cách sửa: lần gọi thứ hai có", len(ghi_loi_dung("lỗi ở file B")),
      "lỗi")
