"""Thử nếu: Sàn Cam tăng hoa hồng thêm 2 điểm phần trăm thì lợi nhuận đổi ra sao.
Chỉ đổi một dòng trong bảng phí rồi tính lại cả tháng (không ghi Excel)."""
from phi_mau import PHI_KENH
from tinh_loi_nhuan import FILE_DON, doc_don, ghep_gia_von, gom_theo_don, \
    tinh_mot_don, vnd


def tinh_san_cam():
    don = gom_theo_don(ghep_gia_von(doc_don(FILE_DON)))
    don = don[(don["Trạng thái"] != "Đã hủy") & (don["Kênh bán"] == "Sàn Cam")]
    kq = don.join(don.apply(tinh_mot_don, axis=1))
    return (kq["Lợi nhuận"].sum(), kq["Doanh thu"].sum(),
            (kq["Lợi nhuận"] < 0).sum())


truoc = tinh_san_cam()
PHI_KENH["Sàn Cam"]["hoa_hong"] = "0.11"          # 9% -> 11% (ví dụ)
sau = tinh_san_cam()

print("Sàn Cam, nếu hoa hồng tăng từ 9% lên 11% (giả định):")
print(f"  {'':<20}{'Hiện tại':>14}{'Sau khi tăng':>16}")
print(f"  {'Lợi nhuận (đồng)':<20}{vnd(truoc[0]):>14}{vnd(sau[0]):>16}")
bien = [f"{x[0] / x[1] * 100:.1f}%".replace(".", ",") for x in (truoc, sau)]
print(f"  {'Biên lợi nhuận':<20}{bien[0]:>14}{bien[1]:>16}")
print(f"  {'Số đơn lỗ':<20}{truoc[2]:>14}{sau[2]:>16}")
giam = truoc[0] - sau[0]
ty_le = f"{giam / truoc[0] * 100:.1f}".replace(".", ",")
print(f"Lợi nhuận Sàn Cam giảm {vnd(giam)} đồng, tức {ty_le}% so với hiện tại")
