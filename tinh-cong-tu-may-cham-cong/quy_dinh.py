"""QUY ĐỊNH MẪU để tính công. Đây chỉ là VÍ DỤ, hãy sửa cho đúng nội quy
lao động và cách tính mà nhân sự, kế toán công ty bạn đang áp dụng."""

THANG = "10/2026"                    # tháng cần tính công
CA_VAO, CA_RA = "08:00", "17:00"     # giờ vào ca, giờ hết ca
NGHI_TRUA = ("12:00", "13:00")       # không tính vào giờ làm
NGAY_LAM_VIEC = [0, 1, 2, 3, 4, 5]   # 0 = thứ Hai ... 5 = thứ Bảy
NGAY_LE = []                         # vd ["02/09/2026"]; tháng 10 không có

TRE_CHO_PHEP = 5        # phút: vào trễ không quá 5 phút thì bỏ qua
TANG_CA_TOI_THIEU = 30  # phút: ở lại sau giờ hết ca từ 30 phút mới tính
LAM_TRON_TANG_CA = 15   # phút: làm tròn xuống theo khối 15 phút
VE_SOM_CAN_XEM = 120    # phút: về sớm từ 120 phút thì đưa vào danh sách xem
CHAM_TRUNG = 2          # phút: hai lần chấm cách nhau dưới 2 phút = 1 lần
GIO_QUA_DEM = 5         # chấm trước 5 giờ sáng = thuộc ngày hôm trước

# Tên cột trong file của máy chấm công -> tên dùng trong script
COT = {"Mã NV": "ma_nv", "Họ tên": "ho_ten", "Ngày giờ chấm": "luc"}
DINH_DANG = "%d/%m/%Y %H:%M:%S"      # ngày/tháng/năm giờ:phút:giây
