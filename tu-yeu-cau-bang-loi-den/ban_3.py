"""BẢN 3 — sửa 2 lỗi mà bài nghiệm thu bắt được ở bản 2, bằng cách gửi lại
đúng 2 trường hợp mẫu bị sai. Bản GIẢ LẬP do kênh tự viết, đã chạy thật."""
import pandas as pd

COT_CAN = ["Mã TU", "Ngày tạm ứng", "Phòng", "Số tiền", "Hạn hoàn ứng"]


def doc_tien(x):
    s = str(x).replace(".", "").replace(" ", "")
    return int(s) if s.isdigit() else None        # gõ bằng chữ: không đoán


def chuan_ma(cot):
    return cot.str.strip().str.upper()            # SỬA 1: " tu-1005" khớp


def xu_ly(tam_ung, hoan_ung, ngay_bao_cao):
    thieu = [c for c in COT_CAN if c not in tam_ung.columns]
    if thieu:
        raise ValueError(f"File tạm ứng thiếu cột: {', '.join(thieu)}")
    tu = tam_ung.copy()
    tu["Mã TU"] = chuan_ma(tu["Mã TU"])
    tu["Số tiền"] = pd.to_numeric(tu["Số tiền"].map(doc_tien))
    ngay = pd.to_datetime(tu["Ngày tạm ứng"], format="%d/%m/%Y")
    han = pd.to_datetime(tu["Hạn hoàn ứng"], format="%d/%m/%Y")  # trống: NaT
    tu["Hạn"] = han.fillna(ngay + pd.Timedelta(days=30))

    hu = hoan_ung.copy()
    hu["Mã TU"] = chuan_ma(hu["Mã TU"])
    hu["Số tiền hoàn"] = pd.to_numeric(hu["Số tiền hoàn"].map(doc_tien))
    da_hoan = hu.groupby("Mã TU")["Số tiền hoàn"].sum()   # SỬA 2: cộng mọi lần
    tu["Đã hoàn"] = tu["Mã TU"].map(da_hoan).fillna(0)
    tu["Còn phải hoàn"] = tu["Số tiền"] - tu["Đã hoàn"]

    bao_cao = pd.Timestamp(ngay_bao_cao)
    tu["Trạng thái"], tu["Ghi chú"] = "Trong hạn", ""
    tu.loc[tu["Còn phải hoàn"] == 0, "Trạng thái"] = "Đã xong"
    qua = (tu["Còn phải hoàn"] > 0) & (bao_cao > tu["Hạn"])
    tu.loc[qua, "Trạng thái"] = "Quá hạn"
    tu.loc[tu["Còn phải hoàn"] < 0, ["Trạng thái", "Ghi chú"]] = [
        "Cần xem", "Hoàn vượt số tạm ứng"]
    tu.loc[tu["Số tiền"].isna(), ["Trạng thái", "Ghi chú"]] = [
        "Cần xem", "Số tiền không đọc được"]
    tu["Số ngày quá hạn"] = (bao_cao - tu["Hạn"]).dt.days.where(qua, 0)

    la = hu[~hu["Mã TU"].isin(tu["Mã TU"])]
    them = pd.DataFrame({"Mã TU": la["Mã TU"], "Đã hoàn": la["Số tiền hoàn"],
                         "Trạng thái": "Cần xem",
                         "Ghi chú": "Mã TU không có trong sổ tạm ứng"})
    return pd.concat([tu, them], ignore_index=True)
