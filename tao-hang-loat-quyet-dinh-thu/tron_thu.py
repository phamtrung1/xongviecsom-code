"""Trộn thư: mẫu Word có ô {{Tên cột}} + danh sách Excel -> mỗi dòng 1 file .docx
Cách dùng: python tron_thu.py MAU.docx DANH_SACH.xlsx SHEET THU_MUC "{Mã NV}_{Họ tên}"
"""
import re
import sys
import unicodedata
import zipfile
from bisect import bisect_right
from datetime import datetime
from difflib import get_close_matches
from pathlib import Path
from xml.sax.saxutils import escape, unescape

from openpyxl import Workbook, load_workbook

O = re.compile(r"\{\{(.+?)\}\}")                       # một ô {{...}}
DOAN = re.compile(r"<w:p[ >].*?</w:p>", re.S)          # một đoạn văn
CHU = re.compile(r"(<w:t(?: [^>]*)?>)(.*?)(</w:t>)", re.S)  # chữ trong 1 run


def chuan(s):                       # so tên cột: bỏ thừa dấu cách, không phân biệt hoa thường
    return " ".join(unicodedata.normalize("NFC", str(s)).split()).casefold()


def dinh_dang(v):                   # giá trị trong ô Excel -> chữ trong văn bản
    if v is None:
        return ""
    if isinstance(v, datetime):
        return f"{v:%d/%m/%Y}"
    if isinstance(v, (int, float)):
        s = f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"
        return s.replace(",", " ").replace(".", ",").replace(" ", ".")
    return " ".join(str(v).split())


def gom_o_bi_cat(chu):
    """Word hay cắt {{Danh hiệu}} thành '{{Danh ' + 'hiệu}}' ở 2 run khác nhau.
    Dồn cả ô về run đầu tiên, các run sau chỉ giữ phần chữ còn lại."""
    for m in O.finditer("".join(chu)):
        dau = [0]
        for c in chu:
            dau.append(dau[-1] + len(c))
        a = bisect_right(dau, m.start()) - 1
        b = bisect_right(dau, m.end() - 1) - 1
        if a != b:
            chu[a] = chu[a][: m.start() - dau[a]] + m.group(0)
            for i in range(a + 1, b):
                chu[i] = ""
            chu[b] = chu[b][m.end() - dau[b]:]
    return chu


def dien_doan(doan, du_lieu):
    the = list(CHU.finditer(doan))
    chu = gom_o_bi_cat([unescape(t.group(2)) for t in the])
    moi = iter(O.sub(lambda m: du_lieu[chuan(m.group(1))], c) for c in chu)
    return CHU.sub(lambda t: '<w:t xml:space="preserve">'
                   + escape(next(moi)) + "</w:t>", doan)


def o_trong_mau(xml):               # tên các ô có trong mẫu (kể cả ô bị cắt)
    ten = []
    for d in DOAN.findall(xml):
        chu = "".join(unescape(t.group(2)) for t in CHU.finditer(d))
        ten += [m.group(1) for m in O.finditer(chu)]
    return list(dict.fromkeys(ten))


def khong_dau(s):                   # tên file không dấu, không ký tự lạ
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^A-Za-z0-9-]+", "_", s).strip("_")


def main(mau, excel, sheet, thu_muc, mau_ten):
    with zipfile.ZipFile(mau) as z:
        cac_phan = {n: z.read(n) for n in z.namelist()}
    xml = cac_phan["word/document.xml"].decode("utf-8")
    ws = load_workbook(excel, data_only=True)[sheet]
    tieu_de, *dong = list(ws.iter_rows(values_only=True))
    cot = {chuan(t): t for t in tieu_de if t}
    o_mau = o_trong_mau(xml)
    thieu = [o for o in o_mau if chuan(o) not in cot]
    if thieu:                        # dừng trước khi tạo bất kỳ file nào
        print(f"DỪNG: mẫu có {len(thieu)} ô không khớp cột nào trong sheet {sheet}:")
        for o in thieu:
            goi_y = get_close_matches(chuan(o), list(cot), n=1, cutoff=0.5)
            print(f"  {{{{{o}}}}}" + (f" -> có phải cột '{cot[goi_y[0]]}'?" if goi_y else ""))
        sys.exit(1)

    Path(thu_muc).mkdir(exist_ok=True)
    nhat_ky, da_tao = [], {}
    for so, hang in enumerate(dong, start=2):           # số dòng như trong Excel
        du_lieu = {chuan(t): dinh_dang(v) for t, v in zip(tieu_de, hang) if t}
        rong = [o for o in o_mau if not du_lieu[chuan(o)]]
        gia_tri = {cot[k]: v for k, v in du_lieu.items()}
        ten = khong_dau(mau_ten.format_map(gia_tri)) + ".docx"
        if rong:
            nhat_ky.append([so, ten, "BỎ QUA", "Trống ô: " + ", ".join(rong)])
            continue
        if ten in da_tao:
            nhat_ky.append([so, ten, "BỎ QUA", f"Trùng tên file với dòng {da_tao[ten]}"])
            continue
        moi = DOAN.sub(lambda d: dien_doan(d.group(0), du_lieu), xml)
        with zipfile.ZipFile(Path(thu_muc) / ten, "w", zipfile.ZIP_DEFLATED) as z:
            for n, noi_dung in cac_phan.items():
                z.writestr(n, moi if n == "word/document.xml" else noi_dung)
        da_tao[ten] = so
        nhat_ky.append([so, ten, "ĐÃ TẠO", ""])

    wb = Workbook()
    wb.active.append(["Dòng Excel", "Tên file", "Kết quả", "Lý do"])
    for d in nhat_ky:
        wb.active.append(d)
    wb.save(f"nhat_ky_{thu_muc}.xlsx")
    bo = [d for d in nhat_ky if d[2] == "BỎ QUA"]
    print(f"Mẫu {mau}: {len(o_mau)} ô cần điền")
    print(f"Sheet {sheet}: {len(dong)} dòng -> {len(da_tao)} file trong {thu_muc}/")
    print(f"Bỏ qua {len(bo)} dòng" + (" (chi tiết trong nhat_ky_"
                                      f"{thu_muc}.xlsx):" if bo else "."))
    for so, ten, _, ly_do in bo:
        print(f"  dòng {so}: {ly_do}")


if __name__ == "__main__":
    main(*sys.argv[1:6])
