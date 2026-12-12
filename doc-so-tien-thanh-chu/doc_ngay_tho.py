"""Cách làm "ngây thơ": ghép chữ số với tên hàng, gặp số 0 thì bỏ qua."""
from ca_kho import CA_KHO, cham_diem
from doc_so import CHU_SO, HANG


def doc_ngay_tho(so):
    if so == 0:
        return "Không đồng"
    nhom = []
    while so:
        nhom.append(so % 1000)
        so //= 1000
    chu = []
    for i in reversed(range(len(nhom))):
        tram, chuc, dv = nhom[i] // 100, nhom[i] // 10 % 10, nhom[i] % 10
        if tram:
            chu += [CHU_SO[tram], "trăm"]
        if chuc:
            chu += [CHU_SO[chuc], "mươi"]
        if dv:
            chu.append(CHU_SO[dv])
        if nhom[i] and HANG[i]:
            chu.append(HANG[i])
    return " ".join(chu).capitalize() + " đồng"


dung = cham_diem(doc_ngay_tho)
print(f"Cách ngây thơ: đúng {dung}/{len(CA_KHO)} ca")
