"""So khớp mã hàng nguyên văn, rồi so lại sau khi chuẩn hóa mã."""
from cau_hinh import COT_GIA, COT_YEU_CAU
from doc_du_lieu import chuan_hoa_ma, doc_bang

ma_gia = {sp["ma"] for sp in doc_bang("bang_gia.xlsx", COT_GIA)}
yeu_cau = doc_bang("yeu_cau_bao_gia.xlsx", COT_YEU_CAU)

khop_nguyen_van = sum(d["ma"] in ma_gia for d in yeu_cau)
print(f"Khớp nguyên văn: {khop_nguyen_van}/{len(yeu_cau)} dòng")
print("Các dòng không khớp:")
for d in yeu_cau:
    if d["ma"] not in ma_gia:
        moi = chuan_hoa_ma(d["ma"])
        ket_qua = "có trong bảng giá" if moi in ma_gia else "VẪN KHÔNG CÓ"
        print(f"  {d['so']}  {d['ma']!r:<9} -> {moi!r:<8} {ket_qua}")
khop = sum(chuan_hoa_ma(d["ma"]) in ma_gia for d in yeu_cau)
print(f"Sau chuẩn hóa: {khop}/{len(yeu_cau)} dòng")
