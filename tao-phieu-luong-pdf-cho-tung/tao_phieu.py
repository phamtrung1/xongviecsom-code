"""Từ bảng lương tạo mỗi nhân viên một phiếu lương PDF có mật khẩu riêng."""
from io import BytesIO
from pathlib import Path

import pandas as pd
from pypdf import PdfReader, PdfWriter

from phieu_luong import COT_TIEN, MAT_KHAU_CHU, dinh_dang, doc_bang_luong, \
    tao_pdf, tinh_phieu, ve_phieu

THU_MUC = Path("phieu_luong_T11")


def bao_ve(noi_dung_pdf, mat_khau):
    """Mã hóa AES-256 một PDF đã vẽ xong, trả về PdfWriter."""
    w = PdfWriter(clone_from=PdfReader(BytesIO(noi_dung_pdf)))
    w.encrypt(mat_khau, MAT_KHAU_CHU, algorithm="AES-256")
    return w


def kiem_tra_mat_khau(mat_khau):
    """Trả về lý do bị từ chối, hoặc None nếu mật khẩu dùng được."""
    if not (isinstance(mat_khau, str) and len(mat_khau) == 6
            and mat_khau.isdigit()):
        return f"mật khẩu {mat_khau!r} chưa đủ 6 số (mất số 0 đầu?)"
    return None


bang, mat_khau = doc_bang_luong("bang_luong_T11_2026.xlsx")
print(f"Đọc bang_luong_T11_2026.xlsx: {len(bang)} nhân viên, "
      f"{bang['Phòng ban'].nunique()} phòng ban")
for cot in COT_TIEN:                    # ô trống tính là 0, nhưng nói rõ
    trong = bang.loc[bang[cot].isna(), "Mã NV"].tolist()
    if trong:
        print(f"Ô trống, tính là 0: {cot} của {', '.join(trong)}")
bang[COT_TIEN] = bang[COT_TIEN].fillna(0)

THU_MUC.mkdir(exist_ok=True)
ket_qua, tong = [], 0
for _, dong in bang.iterrows():
    p = tinh_phieu(dong)
    ma = p["Mã NV"]
    mk = mat_khau.get(ma)
    ly_do = None
    if p["Thực lĩnh"] < 0:
        ly_do = f"thực lĩnh âm ({dinh_dang(p['Thực lĩnh'])} đồng)"
    elif kiem_tra_mat_khau(mk):
        ly_do = kiem_tra_mat_khau(mk)
    ten_file = f"{ma}_T11-2026.pdf"
    if ly_do:
        ket_qua.append([ma, p["Họ tên"], p["Thực lĩnh"], "Bỏ qua", ly_do])
        continue
    pdf = tao_pdf()
    ve_phieu(pdf, p)
    with open(THU_MUC / ten_file, "wb") as f:
        bao_ve(bytes(pdf.output()), mk).write(f)
    tong += p["Thực lĩnh"]
    ket_qua.append([ma, p["Họ tên"], p["Thực lĩnh"], "Đã tạo", ten_file])

pd.DataFrame(ket_qua, columns=["Mã NV", "Họ tên", "Thực lĩnh", "Trạng thái",
                               "File hoặc lý do"]).to_csv(
    "ket_qua_tao_phieu.csv", index=False, encoding="utf-8")
bo_qua = [k for k in ket_qua if k[3] == "Bỏ qua"]
print(f"Đã tạo {len(ket_qua) - len(bo_qua)} phiếu lương PDF có mật khẩu "
      f"trong {THU_MUC}/")
print(f"Bỏ qua {len(bo_qua)} phiếu, không tạo file:")
for ma, _, _, _, ly_do in bo_qua:
    print(f"  {ma}: {ly_do}")
print(f"Tổng thực lĩnh của các phiếu đã tạo: {dinh_dang(tong)} đồng")
print("Mã hóa AES-256, mỗi phiếu một mật khẩu riêng")
