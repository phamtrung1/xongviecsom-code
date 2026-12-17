"""Chọn loại biểu đồ theo CÂU HỎI, không theo thói quen.
Đây là bộ quy tắc gợi ý của video, bạn có thể sửa cho hợp cách làm của mình."""
import pandas as pd

TOI_DA_MIENG_TRON = 5      # biểu đồ tròn chỉ dùng khi có ít phần
TOI_THIEU_MOC_DUONG = 6    # đường cần đủ nhiều mốc thời gian


def chon_loai(theo_thoi_gian: bool, so_nhom: int, ty_trong=False,
              hai_ky=False, chi_tieu=False) -> str:
    if chi_tieu:
        return "Cột thực tế + đường chỉ tiêu"
    if theo_thoi_gian:
        if so_nhom >= TOI_THIEU_MOC_DUONG:
            return "Đường (mỗi kỳ một đường)" if hai_ky else "Đường"
        return "Cột đứng"
    if hai_ky:
        return "Cột cụm: kỳ trước cạnh kỳ này"
    if ty_trong and so_nhom <= TOI_DA_MIENG_TRON:
        return "Tròn (tối đa 5 phần)"
    return "Cột ngang, xếp từ lớn đến nhỏ"


CAU_HOI = [  # (câu hỏi của quản lý, tham số mô tả dữ liệu)
    ("Doanh thu từng tháng đi lên hay đi xuống?",
     dict(theo_thoi_gian=True, so_nhom=11, hai_ky=True)),
    ("Nhóm hàng nào mang về nhiều tiền nhất?",
     dict(theo_thoi_gian=False, so_nhom=8, ty_trong=True)),
    ("Cửa hàng nào tăng, cửa hàng nào giảm?",
     dict(theo_thoi_gian=False, so_nhom=4, hai_ky=True)),
    ("Tháng nào đạt chỉ tiêu, tháng nào hụt?",
     dict(theo_thoi_gian=True, so_nhom=11, chi_tieu=True)),
    ("4 cửa hàng chiếm bao nhiêu phần tổng?",
     dict(theo_thoi_gian=False, so_nhom=4, ty_trong=True)),
    ("Doanh thu 3 tháng gần nhất?",
     dict(theo_thoi_gian=True, so_nhom=3)),
]

if __name__ == "__main__":
    bang = [(hoi, chon_loai(**tham_so)) for hoi, tham_so in CAU_HOI]
    for hoi, loai in bang:
        print(f"{hoi:<44}→ {loai}")
    pd.DataFrame(bang, columns=["Câu hỏi", "Loại biểu đồ"]).to_csv(
        "chon_bieu_do.csv", index=False)
