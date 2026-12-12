"""Viết phiếu mô tả công việc cho việc đứng đầu nhóm Làm ngay, để dán vào
trợ lý AI khi nhờ viết code. Script KHÔNG gọi AI, chỉ soạn văn bản."""
import json
import textwrap

import tieu_chi as tc
from cham_diem import cham_diem, doc_du_lieu, so

nk, dd = doc_du_lieu(tc.NHAT_KY)
bang = cham_diem(nk, dd)
lam = bang[bang["ket_luan"] == "Làm ngay"]
mo_ta = json.load(open("du_lieu/mo_ta_viec.json", encoding="utf-8"))
r = lam.iloc[0]
ten = r["Công việc"]
if ten not in mo_ta:
    raise SystemExit(f"Chưa có mô tả cho '{ten}' trong du_lieu/mo_ta_viec.json")
m = mo_ta[ten]

phieu = [
    f"VIỆC CẦN TỰ ĐỘNG HÓA: {ten}",
    f"Hiện trạng: làm tay {r['so_lan']} lần/tháng, trung bình "
    f"{so(r['phut_tb'], 0)} phút/lần, {r['ngoai_le']:.0%} số lần có ngoại lệ.",
    f"Đầu vào: {m['dau_vao']}",
    f"Đầu ra: {m['dau_ra']}",
    "Quy tắc:",
    *[f"  - {q}" for q in m["quy_tac"]],
    f"Khi gặp ngoại lệ: {m['ngoai_le']}",
    f"Cách tự kiểm tra: {m['kiem_tra']}",
    "Yêu cầu về code: Python 3.12 và pandas; in số dòng đã đọc, đã ghi;"
    " chú thích tiếng Việt; dữ liệu thử là dữ liệu giả, không dùng dữ liệu"
    " thật của công ty.",
]
van_ban = "\n".join(textwrap.fill(d, 76, subsequent_indent="    ")
                    for d in phieu)
open("phieu_mo_ta.txt", "w", encoding="utf-8").write(van_ban + "\n")
print(van_ban)
print(f"-- Đã ghi phieu_mo_ta.txt ({len(van_ban.split())} chữ). "
      "Đọc lại trước khi gửi.")
