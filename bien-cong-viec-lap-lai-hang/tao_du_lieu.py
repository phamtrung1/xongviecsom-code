"""Tạo dữ liệu giả lập (seed cố định) cho một công ty giả định:
1) nhật ký công việc 4 tuần của phòng hành chính – kế toán (5 người, tên giả),
2) bảng đặc điểm từng việc do cả nhóm tự đánh giá,
3) mô tả đầu vào, đầu ra, quy tắc của vài việc để viết phiếu nhờ AI."""
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(2026)
OUT = Path("du_lieu")
OUT.mkdir(exist_ok=True)

BAT_DAU = date(2026, 11, 2)                       # thứ Hai
NGAY_LAM = [BAT_DAU + timedelta(i) for i in range(26)
            if (BAT_DAU + timedelta(i)).weekday() < 5]

# tên việc, lịch (ngày / thứ trong tuần / ngày trong tháng), phút TB, độ lệch,
# người làm, tỷ lệ lần gặp ngoại lệ phải xử lý tay
VIEC = [
    ("Gộp báo cáo bán hàng chi nhánh", "ngày", 35, 8, ["Lan"], 0.05),
    ("Nhập hóa đơn mua vào", "ngày", 50, 15, ["Thảo", "Vy"], 0.15),
    ("Đổi tên, xếp file chứng từ", "ngày", 20, 6, ["Vy"], 0.03),
    ("Trả lời khiếu nại khách hàng", "ngày", 40, 20, ["Minh"], 0.60),
    ("Đối chiếu công nợ khách hàng", 4, 150, 30, ["Thảo"], 0.20),
    ("Gửi email nhắc nợ", 0, 60, 10, ["Thảo"], 0.08),
    ("Cập nhật bảng giá bán", 2, 45, 10, ["Hùng"], 0.10),
    ("Báo cáo KPI phòng kinh doanh", 4, 90, 25, ["Hùng"], 0.25),
    ("Tổng hợp bảng chấm công", "02/11", 300, 30, ["Minh"], 0.20),
    ("Lập tờ khai thuế GTGT", "18/11", 120, 20, ["Lan"], 0.30),
    ("Đặt văn phòng phẩm", "10/11", 30, 5, ["Vy"], 0.00),
]

dong = []
for ten, lich, tb, lech, nguoi, ngoai_le in VIEC:
    ngay = []
    for d in NGAY_LAM:
        if lich == "ngày":
            if random.random() < 0.05:            # hôm đó nghỉ phép, việc dồn
                continue
        elif isinstance(lich, int):
            if d.weekday() != lich:
                continue
        elif d.strftime("%d/%m") != lich:
            continue
        ngay.append(d)
    # đúng tỷ lệ ngoại lệ đã đặt, rơi ngẫu nhiên vào các lần làm
    lan_ngoai_le = set(random.sample(range(len(ngay)),
                                     round(ngoai_le * len(ngay))))
    for i, d in enumerate(ngay):
        co_ngoai_le = i in lan_ngoai_le
        phut = max(5, random.gauss(tb, lech)) * (1.6 if co_ngoai_le else 1)
        dong.append([d.strftime("%d/%m/%Y"), random.choice(nguoi), ten,
                     int(round(phut / 5) * 5), "có" if co_ngoai_le else ""])
dong.sort(key=lambda r: (r[0][6:] + r[0][3:5] + r[0][:2], r[1]))

with open(OUT / "nhat_ky_cong_viec.csv", "w", newline="",
          encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Ngày", "Nhân viên", "Công việc", "Số phút", "Ngoại lệ"])
    w.writerows(dong)

# Cả nhóm ngồi 30 phút, trả lời 4 câu có/không và ước tính giờ viết script
DAC_DIEM = [
    # việc, đầu vào là file có cấu trúc, quy tắc viết ra được,
    # cần phán đoán của con người, quy trình ổn định 6 tháng, giờ viết script
    ("Gộp báo cáo bán hàng chi nhánh", "có", "có", "không", "có", 6),
    ("Nhập hóa đơn mua vào", "có", "có", "không", "có", 16),
    ("Đổi tên, xếp file chứng từ", "có", "có", "không", "có", 4),
    ("Trả lời khiếu nại khách hàng", "không", "không", "có", "có", 40),
    ("Đối chiếu công nợ khách hàng", "có", "có", "không", "có", 20),
    ("Gửi email nhắc nợ", "có", "có", "không", "có", 8),
    ("Cập nhật bảng giá bán", "không", "có", "không", "có", 12),
    ("Báo cáo KPI phòng kinh doanh", "có", "có", "không", "không", 14),
    ("Tổng hợp bảng chấm công", "có", "có", "không", "có", 16),
    ("Lập tờ khai thuế GTGT", "có", "có", "không", "có", 24),
    ("Đặt văn phòng phẩm", "có", "có", "không", "có", 3),
]
with open(OUT / "dac_diem_viec.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Công việc", "Đầu vào có cấu trúc", "Quy tắc rõ",
                "Cần phán đoán", "Ổn định 6 tháng", "Giờ viết script"])
    w.writerows(DAC_DIEM)

MO_TA = {
    "Gộp báo cáo bán hàng chi nhánh": {
        "dau_vao": "Mỗi ngày 6 file Excel của 6 chi nhánh, cùng các cột: "
                   "Ngày, Mã hàng, Số lượng, Doanh thu.",
        "dau_ra": "Một file Excel: sheet Chi tiết (gộp mọi dòng, thêm cột "
                  "Chi nhánh) và sheet Tổng theo chi nhánh.",
        "quy_tac": ["Tên chi nhánh lấy từ tên file.",
                    "Bỏ dòng trống; Doanh thu phải là số.",
                    "Không ghi đè file gốc."],
        "ngoai_le": "Thiếu file hoặc sai tên cột: dừng lại, in rõ file "
                    "nào lỗi, không tự đoán.",
        "kiem_tra": "Tổng doanh thu sau khi gộp bằng tổng của 6 file.",
    },
    "Đổi tên, xếp file chứng từ": {
        "dau_vao": "Thư mục file PDF scan, tên do máy scan tự đặt.",
        "dau_ra": "File đổi tên theo mẫu ngày_loại_số, xếp vào thư mục "
                  "theo tháng.",
        "quy_tac": ["Ngày và số chứng từ lấy từ bảng kê đi kèm.",
                    "Chỉ sao chép, không xóa file gốc."],
        "ngoai_le": "File không có trong bảng kê: để riêng một thư mục.",
        "kiem_tra": "Số file đầu ra bằng số file đầu vào.",
    },
}
(OUT / "mo_ta_viec.json").write_text(json.dumps(MO_TA, ensure_ascii=False,
                                                indent=1), encoding="utf-8")

print(f"Nhật ký: {len(dong)} lần làm việc, {len(NGAY_LAM)} ngày làm việc "
      f"({NGAY_LAM[0]:%d/%m} – {NGAY_LAM[-1]:%d/%m/%Y})")
print(f"  {len({r[1] for r in dong})} nhân viên (tên giả), "
      f"{len({r[2] for r in dong})} đầu việc, "
      f"{sum(r[4] == 'có' for r in dong)} lần có ngoại lệ")
print(f"Đặc điểm việc: {len(DAC_DIEM)} dòng, mô tả chi tiết: {len(MO_TA)} việc")
print("Đã ghi: du_lieu/nhat_ky_cong_viec.csv, du_lieu/dac_diem_viec.csv,")
print("  du_lieu/mo_ta_viec.json  (seed = 2026)")
