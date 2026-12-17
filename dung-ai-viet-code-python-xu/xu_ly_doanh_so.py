"""Code viết theo de_bai_day_du.txt: doanh số thuần T11/2026 theo chi nhánh."""
import re
import sys
from datetime import datetime

import pandas as pd

FILE = sys.argv[1] if len(sys.argv) > 1 else "doanh_so_T11_2026.xlsx"
SHEET, DONG_TIEU_DE = "T11_2026", 4         # dòng 4 trong Excel
CAN_CO = ["Ngày", "Mã đơn", "Chi nhánh", "Thành tiền", "Ghi chú"]
OUT = "bao_cao_doanh_so_T11.xlsx"


def doc_tien(v):
    """Ô số giữ nguyên; chữ kiểu 1.250.000 thì bỏ dấu chấm. Khác: None."""
    if isinstance(v, (int, float)) and not pd.isna(v):
        return int(v)
    if isinstance(v, str) and re.fullmatch(r"\d{1,3}(\.\d{3})*", v.strip()):
        return int(v.strip().replace(".", ""))
    return None


def doc_ngay(v):
    """Ô ngày giữ nguyên; chữ dd/mm/yyyy đọc đúng thứ tự. Khác: None."""
    if isinstance(v, datetime):
        return v
    try:
        return datetime.strptime(str(v).strip(), "%d/%m/%Y")
    except ValueError:
        return None


def kiem_tra_vi_du():
    """Các ví dụ ở mục 6 của đề bài."""
    return [doc_tien("1.250.000") == 1250000, doc_tien(1250000) == 1250000,
            doc_ngay("05/11/2026") == datetime(2026, 11, 5),
            doc_ngay("31/11/2026") is None]


def main():
    ok = kiem_tra_vi_du()
    print(f"Ví dụ trong đề bài: {sum(ok)}/{len(ok)} đúng")
    if not all(ok):
        sys.exit("Dừng: code chưa đúng với ví dụ trong đề bài.")
    df = pd.read_excel(FILE, sheet_name=SHEET, header=DONG_TIEU_DE - 1,
                       dtype=object)
    thieu = [c for c in CAN_CO if c not in df.columns]
    if thieu:
        sys.exit(f"Dừng: file thiếu cột {thieu}.\nCác cột đang có: "
                 + ", ".join(df.columns[:6]) + ",\n  "
                 + ", ".join(df.columns[6:]))
    df["Dòng Excel"] = df.index + DONG_TIEU_DE + 1
    la_tong = df["STT"].astype(str).str.strip().str.lower() == "tổng cộng"
    df = df[~la_tong.cummax()]              # bỏ dòng Tổng cộng trở xuống
    print(f"Đọc {len(df)} dòng đơn hàng (đã bỏ dòng Tổng cộng)")

    df["Tiền"] = df["Thành tiền"].map(doc_tien)
    df["Ngày đọc"] = df["Ngày"].map(doc_ngay)
    ly_do = pd.Series("", index=df.index)
    ly_do[df["Tiền"].isna()] = "Thành tiền trống hoặc không đọc được"
    ly_do[df["Ngày đọc"].isna()] = "Ngày không đọc được"
    xem_lai = df[ly_do != ""].assign(**{"Lý do": ly_do})
    df = df[ly_do == ""]
    trong_thang = df["Ngày đọc"].map(lambda d: (d.year, d.month)) == (2026, 11)
    ngoai = df[~trong_thang]
    df = df[trong_thang].copy()
    tra = df["Ghi chú"].astype(str).str.contains("trả hàng", case=False)
    df["Bán"] = df["Tiền"].where(~tra, 0)
    df["Trả"] = df["Tiền"].where(tra, 0)

    bang = df.groupby("Chi nhánh").agg(**{
        "Số đơn": ("Mã đơn", "count"), "Doanh số bán": ("Bán", "sum"),
        "Trả hàng": ("Trả", "sum")}).reset_index()
    bang["Doanh số thuần"] = bang["Doanh số bán"] - bang["Trả hàng"]
    with pd.ExcelWriter(OUT, engine="openpyxl") as w:
        bang.to_excel(w, sheet_name="Theo chi nhánh", index=False)
        xem_lai[["Dòng Excel", "Mã đơn", "Ngày", "Thành tiền", "Lý do"]] \
            .to_excel(w, sheet_name="Cần xem lại", index=False)

    vn = lambda x: f"{x:,}".replace(",", ".")
    print(f"Bỏ {len(ngoai)} dòng ngoài tháng 11, {len(xem_lai)} dòng "
          "đưa vào Cần xem lại")
    print(f"Tính {len(df)} dòng, trong đó {int(tra.sum())} dòng trả hàng")
    for _, r in bang.iterrows():
        print(f"  {r['Chi nhánh']:<10}{r['Số đơn']:>4} đơn "
              f"{vn(int(r['Doanh số thuần'])):>15} đồng")
    print(f"Tổng doanh số thuần: {vn(int(bang['Doanh số thuần'].sum()))} đồng")
    print(f"Đã ghi {OUT}")


if __name__ == "__main__":
    main()
