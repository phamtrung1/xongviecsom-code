"""BẢN 1 — viết từ đúng MỘT CÂU yêu cầu bằng lời, chưa có phiếu yêu cầu.
Đây là bản GIẢ LẬP do kênh tự viết để tái hiện những chỗ hay bị đoán sai khi
đề bài quá ngắn; không phải đầu ra của một công cụ AI cụ thể."""
import pandas as pd


def xu_ly(tam_ung, hoan_ung, ngay_bao_cao):
    tu = tam_ung.copy()
    so = tu["Số tiền"].str.replace(".", "", regex=False)
    tu["Số tiền"] = pd.to_numeric(so, errors="coerce").fillna(0)   # đoán: 0
    tu["Ngày tạm ứng"] = pd.to_datetime(tu["Ngày tạm ứng"], format="%d/%m/%Y")
    tu["Hạn"] = tu["Ngày tạm ứng"] + pd.Timedelta(days=30)  # bỏ qua hạn riêng

    da_co = tu["Mã TU"].isin(hoan_ung["Mã TU"])      # có hoàn là coi như xong
    tu["Đã hoàn"] = tu["Số tiền"].where(da_co, 0)
    tu["Còn phải hoàn"] = tu["Số tiền"] - tu["Đã hoàn"]

    so_ngay = (pd.Timestamp(ngay_bao_cao) - tu["Hạn"]).dt.days
    tu["Trạng thái"] = "Trong hạn"
    tu.loc[so_ngay >= 0, "Trạng thái"] = "Quá hạn"     # tính cả ngày hạn
    tu.loc[da_co, "Trạng thái"] = "Đã xong"
    tu["Số ngày quá hạn"] = so_ngay.where(tu["Trạng thái"] == "Quá hạn", 0)
    tu["Ghi chú"] = ""
    return tu
