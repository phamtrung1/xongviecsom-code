"""Bốn cách làm nhanh hay gặp, chấm điểm bằng đáp án."""
import json
import re
from pathlib import Path

import pandas as pd

from chuyen_ca_file import COT_SO, THU_MUC, TEN_SHEET, doc_file


def chi_o_so(o):
    """Như khi cộng bằng hàm SUM: ô chữ bị bỏ qua."""
    return o if isinstance(o, (int, float)) and o == o else None


def to_numeric(o):
    v = pd.to_numeric(pd.Series([o], dtype=object), errors="coerce")[0]
    return None if pd.isna(v) else float(v)


def xoa_het_dau(o):
    """Xóa mọi ký tự không phải chữ số."""
    if not isinstance(o, str):
        return chi_o_so(o)
    so = re.sub(r"\D", "", o)
    if not so:
        return None
    return -int(so) if ("-" in o or "(" in o) else int(so)


def kieu_viet_moi_o(o):
    """Bỏ dấu chấm, đổi dấu phẩy thành dấu chấm, cho mọi ô."""
    if not isinstance(o, str):
        return chi_o_so(o)
    s = re.sub(r"[^\d,.]", "", o).replace(".", "").replace(",", ".")
    try:
        v = float(s)
    except ValueError:
        return None
    return -v if ("-" in o or "(" in o) else v


CACH = {"Chỉ cộng ô số": chi_o_so, "pd.to_numeric": to_numeric,
        "Xóa hết dấu . ,": xoa_het_dau, "Kiểu Việt mọi ô": kieu_viet_moi_o}


def vn(x):
    return f"{x:,.0f}".replace(",", ".")


def main():
    dap_an = json.loads(Path("dap_an.json").read_text())
    khoa = {"ban_hang_T11_2026.xlsx": "ban_hang",
            "nhap_kho_T11_2026.csv": "nhap_kho"}
    diem = {k: {"Đúng": 0, "Sai": 0, "Trống": 0} for k in CACH}
    tong = {k: {} for k in CACH}
    tong_dung, so_o = {}, 0
    for ten, sheet in TEN_SHEET.items():
        df, da = doc_file(THU_MUC / ten), dap_an[khoa[ten]]
        tong_dung[sheet] = sum(r["Thành tiền"] for r in da)
        for k, ham in CACH.items():
            tong[k][sheet] = sum(ham(o) or 0 for o in df["Thành tiền"])
        for c in [c for c in COT_SO if c in df.columns]:
            for i, o in df[c].items():
                if c in da[i]["hong"]:
                    continue
                so_o += 1
                for k, ham in CACH.items():
                    v = ham(o)
                    kq = ("Trống" if v is None else
                          "Đúng" if abs(v - da[i][c]) < 1e-6 else "Sai")
                    diem[k][kq] += 1
    print(f"Chấm 4 cách làm nhanh trên {vn(so_o)} ô số (bỏ 3 ô hỏng thật):")
    print(f"  {'Cách':<18}{'Đúng':>7}{'Sai':>7}{'Trống':>7}")
    for k, d in diem.items():
        print(f"  {k:<18}{d['Đúng']:>7}{d['Sai']:>7}{d['Trống']:>7}")
    for sheet, dung in tong_dung.items():
        print(f"Tổng Thành tiền {sheet} (đáp án {vn(dung)} đ):")
        for k in CACH:
            print(f"  {k:<18}{vn(tong[k][sheet]):>20} đ")
    Path("cach_nhanh.json").write_text(json.dumps(
        {"diem": diem, "tong": tong, "dap_an": tong_dung, "so_o": so_o},
        ensure_ascii=False))


if __name__ == "__main__":
    main()
