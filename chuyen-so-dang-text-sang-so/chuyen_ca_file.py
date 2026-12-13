"""Chuyển các cột số dạng chữ trong file xuất từ phần mềm sang số thật."""
from collections import Counter
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

from chuyen_so import doc_so, quyet_dinh

THU_MUC = Path("du_lieu")
KET_QUA = Path("ket_qua/so_lieu_da_chuyen.xlsx")
COT_SO = ["Số lượng", "Đơn giá", "Thành tiền", "Phí vận chuyển"]
COT_CO_LE = {"Số lượng"}           # các cột khác là tiền đồng, không có phần lẻ
TEN_SHEET = {"ban_hang_T11_2026.xlsx": "Bán hàng",
             "nhap_kho_T11_2026.csv": "Nhập kho"}


def doc_file(p):
    if p.suffix == ".csv":                       # giữ nguyên chữ, không đoán
        return pd.read_csv(p, dtype=str, keep_default_na=False,
                           encoding="utf-8-sig")
    return pd.read_excel(p, dtype=object)        # ô số là số, ô chữ là chữ


def chon_quy_uoc(df, cot_so):
    """Mỗi cột theo bằng chứng của nó; cột không có bằng chứng theo cả file."""
    rieng, ca_file = {}, Counter()
    for c in cot_so:
        rieng[c], phieu = quyet_dinh(df[c])
        ca_file += phieu
    chung = ca_file.most_common(1)[0][0] if ca_file else None
    return {c: (rieng[c], "theo cột") if rieng[c] else (chung, "theo cả file")
            for c in cot_so}


def xu_ly(df, ten):
    cot_so = [c for c in COT_SO if c in df.columns]
    quy_uoc = chon_quy_uoc(df, cot_so)
    can_xem, thong_ke = [], []
    for c in cot_so:
        dem, moi = Counter(), []
        for i, o in df[c].items():
            so, ly_do = doc_so(o, quy_uoc[c][0])
            if so is not None and c not in COT_CO_LE and so != int(so):
                so, ly_do = None, "tiền đồng mà có phần lẻ"
            dem[ly_do] += 1
            if so is None:
                can_xem.append({"Tệp": ten, "Dòng Excel": i + 2, "Cột": c,
                                "Giá trị gốc": str(o), "Lý do": ly_do})
                moi.append(o)                    # giữ nguyên để bạn sửa
            else:
                moi.append(float(so) if c in COT_CO_LE else int(so))
        df[c] = pd.Series(moi, index=df.index, dtype=object)
        thong_ke.append((c, *quy_uoc[c], dem))
    # Kiểm tra chéo: Thành tiền phải bằng Số lượng × Đơn giá (lệch ≤ 1 đồng)
    so_lech = 0
    for i, r in df.iterrows():
        sl, dg, tt = r["Số lượng"], r["Đơn giá"], r["Thành tiền"]
        if all(isinstance(x, (int, float)) for x in (sl, dg, tt)):
            if abs(round(sl * dg) - tt) > 1:
                so_lech += 1
                can_xem.append({"Tệp": ten, "Dòng Excel": i + 2,
                                "Cột": "Thành tiền", "Giá trị gốc": str(tt),
                                "Lý do": "lệch Số lượng × Đơn giá"})
    return df, can_xem, thong_ke, so_lech


def dinh_dang(duong_dan, o_can_xem):
    wb = load_workbook(duong_dan)
    cam = PatternFill("solid", fgColor="F8CBAD")
    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        for o in ws[1]:
            o.font = Font(bold=True)
        tieu_de = [o.value for o in ws[1]]
        for j, ten_cot in enumerate(tieu_de, start=1):
            ws.column_dimensions[ws.cell(1, j).column_letter].width = 18
            if ten_cot in COT_SO:
                kieu = "#,##0.00" if ten_cot in COT_CO_LE else "#,##0"
                for (o,) in ws.iter_rows(min_row=2, min_col=j, max_col=j):
                    o.number_format = kieu
                    if (ws.title, o.row, ten_cot) in o_can_xem:
                        o.fill = cam
    wb.save(duong_dan)


def main():
    KET_QUA.parent.mkdir(exist_ok=True)
    bang, tat_ca_can_xem = {}, []
    for ten, sheet in TEN_SHEET.items():
        df, can_xem, thong_ke, so_lech = xu_ly(doc_file(THU_MUC / ten), ten)
        bang[sheet] = df
        tat_ca_can_xem += can_xem
        print(f"{sheet} ({ten}): {len(df)} dòng")
        print(f"  {'Cột':<15}{'Quy ước':<20}{'Số sẵn':>7}{'Chữ→số':>8}"
              f"{'Cần xem':>9}")
        for c, qu, nguon, dem in thong_ke:
            ten_qu = {"vn": "1.250,5", "us": "1,250.5", None: "chưa rõ"}[qu]
            loi = sum(v for k, v in dem.items()
                      if k not in ("đã là số", "chữ -> số"))
            print(f"  {c:<15}{ten_qu + ' ' + nguon:<20}"
                  f"{dem['đã là số']:>7}{dem['chữ -> số']:>8}{loi:>9}")
        print(f"  Kiểm tra chéo SL × ĐG: {so_lech} dòng lệch")
    xem = pd.DataFrame(tat_ca_can_xem)
    with pd.ExcelWriter(KET_QUA, engine="openpyxl") as w:
        for sheet, df in bang.items():
            df.to_excel(w, sheet_name=sheet, index=False)
        xem.to_excel(w, sheet_name="Cần kiểm tra", index=False)
    o_can_xem = {(TEN_SHEET[r["Tệp"]], r["Dòng Excel"], r["Cột"])
                 for r in tat_ca_can_xem}
    dinh_dang(KET_QUA, o_can_xem)
    print(f"Cần kiểm tra: {len(xem)} ô, tô cam trong file, giữ nguyên chữ gốc")
    for r in tat_ca_can_xem:
        print(f"  {r['Tệp'][:8]} dòng {r['Dòng Excel']:>3} · {r['Cột']}: "
              f"'{r['Giá trị gốc']}' → {r['Lý do']}")
    print(f"Đã ghi {KET_QUA} (3 sheet)")


if __name__ == "__main__":
    main()
