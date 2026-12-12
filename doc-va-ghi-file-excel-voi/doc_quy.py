"""Gom thao tác 3-8 thành một hàm: đọc sạch cả quý từ sổ xuất kho."""
import pandas as pd


def doc_quy(file):
    """Đọc mọi sheet 'Tháng ...', trả về một bảng sạch, có cột Sheet."""
    cac_thang = [t for t in pd.ExcelFile(file).sheet_names
                 if t.startswith("Tháng")]          # bỏ qua sheet Ghi chú
    tat_ca = pd.read_excel(file, sheet_name=cac_thang, header=3, skipfooter=1,
                           dtype={"Mã NV": str, "Số phiếu": str},
                           na_values={"Đơn giá": ["-"]})
    cac_bang = []
    for ten, bang in tat_ca.items():
        if not pd.api.types.is_datetime64_any_dtype(bang["Ngày"]):
            bang["Ngày"] = pd.to_datetime(bang["Ngày"], format="%d/%m/%Y",
                                          errors="coerce")
        sai = bang[bang["Ngày"].isna()]
        if len(sai):                      # dừng lại, chỉ rõ dòng Excel bị sai
            dong = ", ".join(str(i + 5) for i in sai.index)
            raise ValueError(f"Sheet '{ten}': ngày không hợp lệ ở dòng {dong}")
        bang.insert(0, "Sheet", ten)
        cac_bang.append(bang)
    quy = pd.concat(cac_bang, ignore_index=True)
    if quy["Mặt hàng"].str.contains("Tổng cộng").any():
        raise ValueError("Còn dòng Tổng cộng trong dữ liệu")
    return quy
