"""So sánh 2 file Excel theo cột khóa: tìm dòng thêm mới, bị xóa, bị sửa.

Cách dùng: python so_sanh.py [file_cũ] [file_mới]
"""
import numbers
import sys
import unicodedata

import pandas as pd
from openpyxl.comments import Comment
from openpyxl.styles import Font, PatternFill

KHOA = "Mã hàng"                                  # cột nhận diện mỗi dòng
SO_SANH = ["Tên hàng", "ĐVT", "Nhóm hàng", "Đơn giá"]
COT_SO = ["Đơn giá"]                              # cột tiền: so theo giá trị
NGUONG = 0.20                                     # đổi giá từ 20% thì đánh dấu
KET_QUA = "ket_qua_so_sanh.xlsx"


def chuan_chu(cot):
    """Cùng nội dung thì cùng chuỗi: Unicode dựng sẵn, bỏ dấu cách thừa."""
    cot = cot.astype("string").fillna("")
    cot = cot.map(lambda x: unicodedata.normalize("NFC", x))
    return cot.str.split().str.join(" ")


def chuan_so(cot):
    """Ô số giữ nguyên; ô chữ như '45.000' hay '45.000 đ' đọc thành 45000."""
    la_so = cot.map(lambda x: isinstance(x, (int, float)))
    chu = cot.where(~la_so).astype("string").str.replace(r"\D", "", regex=True)
    so = pd.to_numeric(cot.where(la_so), errors="coerce").astype("Float64")
    so = so.fillna(pd.to_numeric(chu, errors="coerce").astype("Float64"))
    return so.round().astype("Int64")


def dep(v):
    """45000 -> '45.000' (kiểu Việt Nam); chữ giữ nguyên."""
    if isinstance(v, numbers.Integral):
        return f"{v:,}".replace(",", ".")
    return str(v)


def doc(duong_dan):
    df = pd.read_excel(duong_dan, dtype=object)   # giữ ô y như trong file
    thieu = [c for c in [KHOA] + SO_SANH if c not in df.columns]
    if thieu:
        sys.exit(f"LỖI {duong_dan}: thiếu cột {thieu}; "
                 f"đang có {list(df.columns)}")
    df = df[[KHOA] + SO_SANH].copy()
    df[KHOA] = chuan_chu(df[KHOA]).str.upper().str.replace(" ", "")
    for c in SO_SANH:
        df[c] = chuan_so(df[c]) if c in COT_SO else chuan_chu(df[c])
    trung = df[df[KHOA].duplicated(keep=False)]
    if len(trung) or (df[KHOA] == "").any():
        print(f"LỖI {duong_dan}: cột {KHOA} phải có và không được trùng.")
        for ma, nhom in trung.groupby(KHOA):
            dong = ", ".join(str(i + 2) for i in nhom.index)  # dòng trong Excel
            print(f"  {ma} xuất hiện {len(nhom)} lần, ở dòng {dong}")
        print("Sửa file (gộp hoặc xóa dòng trùng) rồi chạy lại. Chưa so sánh gì.")
        sys.exit(1)
    return df


def so_sanh(cu, moi):
    g = cu.merge(moi, on=KHOA, how="outer", suffixes=(" cũ", " mới"),
                 indicator=True)
    them = g[g["_merge"] == "right_only"]
    xoa = g[g["_merge"] == "left_only"]
    chung = g[g["_merge"] == "both"]
    sua = []
    for c in SO_SANH:
        a, b = chung[f"{c} cũ"], chung[f"{c} mới"]
        khac = a.ne(b) & ~(a.isna() & b.isna())
        for _, r in chung[khac].iterrows():
            lech = ""
            if c in COT_SO and pd.notna(r[f"{c} cũ"]) and r[f"{c} cũ"]:
                lech = (r[f"{c} mới"] - r[f"{c} cũ"]) / r[f"{c} cũ"]
            sua.append({KHOA: r[KHOA], "Tên hàng": r["Tên hàng mới"],
                        "Cột": c, "Giá trị cũ": r[f"{c} cũ"],
                        "Giá trị mới": r[f"{c} mới"], "Chênh lệch": lech})
    sua = pd.DataFrame(sua, columns=[KHOA, "Tên hàng", "Cột", "Giá trị cũ",
                                     "Giá trị mới", "Chênh lệch"])
    return them, xoa, sua


def ghi_excel(moi, them, xoa, sua, nghi, tom_tat):
    lay = lambda df, duoi: df[[KHOA] + [f"{c} {duoi}" for c in SO_SANH]] \
        .set_axis([KHOA] + SO_SANH, axis=1)
    bang = {"Tóm tắt": tom_tat, "Thêm mới": lay(them, "mới"),
            "Bị xóa": lay(xoa, "cũ"), "Bị sửa": sua, "Nghi đổi mã": nghi,
            "Bản mới tô màu": moi}
    xanh, vang = PatternFill("solid", fgColor="C6EFCE"), PatternFill(
        "solid", fgColor="FFEB9C")
    with pd.ExcelWriter(KET_QUA, engine="openpyxl") as w:
        for ten, df in bang.items():
            df.to_excel(w, sheet_name=ten, index=False)
            ws = w.sheets[ten]
            ws.freeze_panes = "A2"
            for o in ws[1]:
                o.font = Font(bold=True)
            for i, c in enumerate(df.columns, 1):
                rong = max([len(str(c))] + [len(str(v)) for v in df[c]])
                ws.column_dimensions[ws.cell(1, i).column_letter].width = \
                    min(rong + 3, 45)
        # Sheet cuối: bản mới, dòng thêm tô xanh, ô bị sửa tô vàng + ghi chú
        ws = w.sheets["Bản mới tô màu"]
        dong = {ma: i + 2 for i, ma in enumerate(moi[KHOA])}
        cot = {c: i + 1 for i, c in enumerate(moi.columns)}
        for ma in them[KHOA]:
            for o in ws[dong[ma]]:
                o.fill = xanh
        for _, r in sua.iterrows():
            o = ws.cell(dong[r[KHOA]], cot[r["Cột"]])
            o.fill = vang
            o.comment = Comment(f"Bản cũ: {dep(r['Giá trị cũ'])}",
                                "so_sanh.py")


def main():
    f_cu = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/bang_gia_T11.xlsx"
    f_moi = sys.argv[2] if len(sys.argv) > 2 else "du_lieu/bang_gia_T12.xlsx"
    cu, moi = doc(f_cu), doc(f_moi)
    them, xoa, sua = so_sanh(cu, moi)
    # Cùng tên hàng, một bên Bị xóa một bên Thêm mới: có thể chỉ là đổi mã
    nghi = xoa[[KHOA, "Tên hàng cũ"]].merge(
        them[[KHOA, "Tên hàng mới"]], left_on="Tên hàng cũ",
        right_on="Tên hàng mới", suffixes=(" cũ", " mới"))
    nghi = nghi[[f"{KHOA} cũ", f"{KHOA} mới", "Tên hàng cũ"]].set_axis(
        ["Mã cũ", "Mã mới", "Tên hàng"], axis=1)
    lon = sua[(sua["Cột"].isin(COT_SO))
              & (sua["Chênh lệch"].map(lambda x: x != "" and abs(x) >= NGUONG))]
    n_sua = sua[KHOA].nunique()
    tom_tat = pd.DataFrame({
        "Mục": ["Mã ở bản cũ", "Mã ở bản mới", "Thêm mới", "Bị xóa",
                "Bị sửa (mã)", "Bị sửa (ô)", "Không đổi", "Nghi đổi mã (cặp)",
                f"Đổi giá từ {NGUONG:.0%}"],
        "Số lượng": [len(cu), len(moi), len(them), len(xoa), n_sua, len(sua),
                     len(cu) - len(xoa) - n_sua, len(nghi), len(lon)]})
    ghi_excel(moi, them, xoa, sua, nghi, tom_tat)

    print(f"Bản cũ : {f_cu:<28}{len(cu):>4} mã")
    print(f"Bản mới: {f_moi:<28}{len(moi):>4} mã")
    print(f"So theo cột khóa '{KHOA}', so {len(SO_SANH)} cột: "
          + ", ".join(SO_SANH))
    print("Kết quả:")
    for _, r in tom_tat.iloc[2:].iterrows():
        print(f"  {r['Mục']:<20}: {r['Số lượng']}")
    print("Ô bị sửa theo cột: " + ", ".join(
        f"{c} {n}" for c, n in sua["Cột"].value_counts().items()))
    for _, r in nghi.iterrows():
        print(f"  Nghi đổi mã: {r['Mã cũ']} -> {r['Mã mới']}  {r['Tên hàng']}")
    print(f"Đã ghi {KET_QUA}: 6 sheet, ô sửa tô vàng kèm giá trị cũ")


if __name__ == "__main__":
    main()
