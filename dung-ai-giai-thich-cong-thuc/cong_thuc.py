"""Ba phiên bản công thức tính thưởng quý (ô H2) dùng trong video.

GOC      : công thức người cũ để lại trong file thưởng quý.
AI_VIET  : bản viết lại "cho dễ đọc" theo kiểu trợ lý AI hay trả về.
           ĐÂY LÀ BẢN GIẢ LẬP do kênh tự viết để minh họa, không phải
           đầu ra của một công cụ AI cụ thể nào.
DA_SUA   : bản viết lại sau khi kiểm tra và sửa.
"""

COT = {
    "A": "Mã NV",
    "B": "Họ tên",
    "C": "Bộ phận",
    "D": "Doanh số quý (đồng)",
    "E": "Chỉ tiêu quý (đồng)",
    "F": "Số ngày nghỉ không phép",
    "G": "Thâm niên (năm)",
}

GOC = ('=IF(A2="","",IF(AND(D2>=E2*1.2,F2=0),ROUND(D2*5%,-3),'
       'IF(D2>=E2,ROUND(D2*IF(G2>=3,3%,2.5%),-3),'
       'IF(D2>=E2*0.8,500000,0))))')

AI_VIET = """=LET(ds, D2, ct, E2,
  IFS(A2="", "",
      ds>=ct*1.2, ROUND(ds*5%, -3),
      ds>=ct, ROUND(ds*IF(G2>3, 3%, 2.5%), -3),
      ds>=ct*0.8, 500000,
      TRUE, 0))"""

DA_SUA = """=LET(ds, D2, ct, E2, nghi, F2, tn, G2,
  IFS(A2="", "",
      AND(ds>=ct*1.2, nghi=0), ROUND(ds*5%, -3),
      ds>=ct, ROUND(ds*IF(tn>=3, 3%, 2.5%), -3),
      ds>=ct*0.8, 500000,
      TRUE, 0))"""

# Mới sửa một chỗ: thêm lại điều kiện nghỉ không phép, chưa sửa G2>3
SUA_MOT_CHO = AI_VIET.replace("ds>=ct*1.2,", "AND(ds>=ct*1.2, F2=0),")

# Bản AI_VIET sau khi đi qua khung chat hoặc Word: dấu nháy bị đổi thành
# dấu nháy cong. Excel không nhận loại dấu này.
DAN_TU_CHAT = AI_VIET.replace('""', "“”")

CAC_BAN = {"goc": GOC, "ai_viet": AI_VIET, "sua_mot_cho": SUA_MOT_CHO,
           "da_sua": DA_SUA, "dan_tu_chat": DAN_TU_CHAT}
TEN_BAN = {"goc": "gốc", "ai_viet": "AI viết lại",
           "sua_mot_cho": "mới sửa một chỗ", "da_sua": "đã sửa",
           "dan_tu_chat": "dán từ khung chat"}
