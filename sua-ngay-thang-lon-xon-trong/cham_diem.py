"""Chấm điểm bằng đáp án (dap_an.csv): cách "để pandas tự đoán" so với script.
Đọc lại chính file Excel script đã ghi, rồi xuất dữ liệu cho hình minh họa."""
import html
import json
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from sua_ngay import COT, THU_MUC, doc_tep

tho = pd.concat([df[[COT]].assign(tep=p.name, dong=range(2, len(df) + 2))
                 for p in sorted(THU_MUC.glob("hoa_don_*.*"))
                 for df in [doc_tep(p)]], ignore_index=True)
dap = pd.read_csv("dap_an.csv", dtype={"dong": int}, keep_default_na=False)
dap = tho[["tep", "dong"]].merge(dap, on=["tep", "dong"], how="left")
dap["ngay_dung"] = pd.to_datetime(dap["ngay_dung"], format="%Y-%m-%d",
                                  errors="coerce")


def cham(du_doan):
    """Số dòng ra ngày đúng / ra ngày SAI / không ra ngày (để trống)."""
    d = pd.Series(pd.to_datetime(du_doan, errors="coerce")).dt.normalize()
    dung = d.notna() & (d == dap["ngay_dung"])
    sai = d.notna() & ~dung
    return int(dung.sum()), int(sai.sum()), int(d.isna().sum()), sai


# Cách 1 và 2: gộp rồi để pandas tự đoán cả cột (kiểu tháng trước / ngày trước)
doan_1 = pd.to_datetime(tho[COT], errors="coerce", format="mixed")
doan_2 = pd.to_datetime(tho[COT], errors="coerce", format="mixed",
                        dayfirst=True)

# Cách 3: script. Đọc lại file Excel đã ghi để chấm đúng thứ người dùng nhận.
tot = pd.read_excel("hoa_don_da_sua.xlsx", sheet_name="Hóa đơn")
loi = pd.read_excel("hoa_don_da_sua.xlsx", sheet_name="Cần kiểm tra")
khoa = list(zip(dap["tep"], dap["dong"]))
theo_dong = dict(zip(zip(tot["Tệp"], tot["Dòng gốc"]), tot[COT]))
doan_3 = [theo_dong.get(k) for k in khoa]
tu_doan = dict(zip(khoa, doan_1))

ket_qua = {"Pandas tự đoán": cham(doan_1),
           "Pandas, dayfirst=True": cham(doan_2),
           "Script sửa ngày": cham(doan_3)}
hong = int(dap["ngay_dung"].isna().sum())
print(f"Chấm {len(dap)} dòng bằng đáp án ({hong} ô hỏng thật, không có ngày đúng):")
print(f"  {'Cách làm':<24}{'Ngày đúng':>10}{'Ngày SAI':>10}{'Để trống':>10}")
for ten, (d, s, t, _) in ket_qua.items():
    print(f"  {ten:<24}{d:>10}{s:>10}{t:>10}")

# Sai theo từng tệp: lỗi nằm ở đâu, và đổi dayfirst chỉ dời lỗi đi chỗ khác
print(f"Số dòng SAI theo tệp:   {'tự đoán':>10}{'dayfirst':>10}{'script':>10}")
sai = pd.DataFrame({k: v[3] for k, v in ket_qua.items()})
for tep, n in sai.groupby(dap["tep"], sort=False).sum().iterrows():
    print(f"  {tep:<22}" + "".join(f"{int(x):>10}" for x in n))

# Kiểm tra kiểu ô trong file Excel đã ghi: phải là ô ngày thật
ws = load_workbook("hoa_don_da_sua.xlsx")["Hóa đơn"]
c = [o.value for o in ws[1]].index(COT)
o_ngay = [r[c] for r in ws.iter_rows(min_row=2)]
print(f"File đã ghi: {sum(o.is_date for o in o_ngay)}/{len(o_ngay)} ô là "
      f"ngày thật, định dạng {o_ngay[0].number_format}")

# --- dữ liệu cho hình minh họa (đều lấy từ kết quả thật ở trên) ---
# 1) Bảng trước/sau: mỗi kiểu giá trị gốc một ví dụ
tot["Tự đoán"] = [tu_doan[k] for k in zip(tot["Tệp"], tot["Dòng gốc"])]
mau = tot.groupby("Cách đọc", sort=False).head(1)
bang = pd.DataFrame({
    "Tệp": mau["Tệp"].str.replace("hoa_don_", "").str.split(".").str[0],
    "Giá trị gốc": mau["Giá trị gốc"],
    "Pandas tự đoán": mau["Tự đoán"].map(
        lambda x: "không đọc được" if pd.isna(x) else f"{x:%d/%m/%Y}"),
    "Script sửa": mau[COT].map(lambda x: f"{x:%d/%m/%Y}"),
    "Cách đọc": mau["Cách đọc"]})
bang.to_csv("truoc_sau.csv", index=False)
print("Mỗi kiểu ô một ví dụ (gốc -> tự đoán -> script):")
for _, r in bang.iterrows():
    print(f"  {r['Tệp']:<8}{r['Giá trị gốc']:<24}{r['Pandas tự đoán']:<16}"
          f"{r['Script sửa']}")

# 2) Bảng Cần kiểm tra (đủ các dòng); lần chấm lại ghi sang tệp khác
loi.to_csv(f"can_kiem_tra{'_lan2' if 'lan2' in sys.argv else ''}.csv",
           index=False)

# 3) Biểu đồ: số dòng đúng của từng cách
json.dump([{"label": k, "value": v[0]} for k, v in ket_qua.items()],
          open("so_dong_dung.json", "w", encoding="utf-8"), ensure_ascii=False)

# 4) Mẫu dữ liệu thô: 2 dòng đầu mỗi tệp
mau_tho = tho.groupby("tep", sort=False).head(2).copy()
KIEU = {"datetime": "ô ngày", "Timestamp": "ô ngày", "int": "số", "str": "chữ"}
mau_tho["Kiểu ô"] = mau_tho[COT].map(lambda v: KIEU.get(type(v).__name__,
                                                        type(v).__name__))
mau_tho[COT] = mau_tho[COT].map(lambda v: f"{v:%Y-%m-%d}"
                                if hasattr(v, "year") else str(v))
mau_tho[["tep", COT, "Kiểu ô"]].rename(columns={"tep": "Tệp"}).to_csv(
    "mau_tho.csv", index=False)
print("Dữ liệu thô, 2 dòng đầu mỗi tệp:")
for _, r in mau_tho.iterrows():
    print(f"  {r['tep']:<22}{r[COT]:<20}{r['Kiểu ô']}")

# 5) Bảng xem trước (HTML): ô đỏ là chỗ pandas tự đoán sai
dong = []
for _, r in bang.iterrows():
    sai = r["Pandas tự đoán"] != r["Script sửa"]
    dong.append("<tr>" + "".join(
        f"<td{' class=sai' if sai and k == 'Pandas tự đoán' else ''}>"
        f"{html.escape(str(r[k]))}</td>" for k in bang.columns) + "</tr>")
d_, s_, t_, _ = ket_qua["Pandas tự đoán"]
d3, s3, t3, _ = ket_qua["Script sửa ngày"]
trang = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><style>
body{{margin:0;width:1600px;height:480px;overflow:hidden;background:#fff;
font-family:Arial,Helvetica,sans-serif;color:#1d2b26}}
h1{{font-size:34px;margin:20px 30px 4px}} p{{font-size:23px;margin:0 30px 14px;
color:#55655f}} table{{border-collapse:collapse;margin:0 30px;width:1540px}}
th{{background:#1F6F54;color:#fff;font-size:24px;padding:9px;text-align:left}}
td{{font-size:25px;padding:8px 10px;border-bottom:1px solid #d9e2dd}}
tr:nth-child(even) td{{background:#f4f8f6}} td.sai{{background:#F8CBAD!important}}
</style><h1>Bảng kết quả: cùng giá trị gốc, hai cách đọc</h1>
<p>{len(dap)} dòng · pandas tự đoán: {d_} ngày đúng, {s_} ngày sai ·
script: {d3} ngày đúng, {s3} ngày sai, {t3} dòng chờ kiểm tra · ô cam: đọc sai</p>
<table><tr>{''.join(f'<th>{html.escape(k)}</th>' for k in bang.columns)}</tr>
{''.join(dong)}</table>"""
Path("truoc_sau.html").write_text(trang, encoding="utf-8")
print("Đã xuất: truoc_sau.csv/.html, can_kiem_tra.csv, so_dong_dung.json,")
print("  mau_tho.csv")
