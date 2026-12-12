"""Tạo sẵn tệp cài lịch cho Windows (schtasks) và Mac (launchd).

Script này CHỈ ghi tệp vào thư mục lich/, không tự cài lịch lên máy.
Sửa 4 dòng cấu hình dưới đây theo máy của bạn rồi chạy lại.
"""
import plistlib
from pathlib import Path, PurePosixPath, PureWindowsPath

GIO, PHUT = 7, 30
WIN_THU_MUC = PureWindowsPath(r"C:\TuDong")           # thư mục dự án (Windows)
MAC_THU_MUC = PurePosixPath("/Users/ten_ban/TuDong")  # thư mục dự án (Mac)
TEN = "BaoCaoSang"

Path("lich").mkdir(exist_ok=True)

# ---- Windows: Task Scheduler qua lệnh schtasks
win_py = WIN_THU_MUC / ".venv" / "Scripts" / "pythonw.exe"   # không hiện cửa sổ
win_script = WIN_THU_MUC / "bao_cao_sang.py"
tn = f'"XongViecSom\\{TEN}"'
cmd = [
    "@echo off",
    "rem Tao lich chay bao cao moi sang (chay file nay mot lan)",
    f"schtasks /Create /F /TN {tn} /SC DAILY /ST {GIO:02d}:{PHUT:02d} ^",
    f'  /TR "{win_py} {win_script}"',
    "rem Chay thu ngay bay gio (khong doi lich):",
    f"schtasks /Run /TN {tn}",
    "rem Xem lan chay gan nhat (dong Last Result la ma thoat):",
    f"schtasks /Query /TN {tn} /V /FO LIST",
]
Path("lich/tao_lich_windows.cmd").write_text("\r\n".join(cmd) + "\r\n",
                                             encoding="ascii")

# ---- Mac: launchd, một tệp .plist trong ~/Library/LaunchAgents
nhan = f"vn.xongviecsom.{TEN.lower()}"
lich_mac = {
    "Label": nhan,
    "ProgramArguments": [str(MAC_THU_MUC / ".venv/bin/python"),
                         str(MAC_THU_MUC / "bao_cao_sang.py")],
    "StartCalendarInterval": {"Hour": GIO, "Minute": PHUT},
    "StandardOutPath": str(MAC_THU_MUC / "launchd_ra.txt"),
    "StandardErrorPath": str(MAC_THU_MUC / "launchd_loi.txt"),
}
plist = Path(f"lich/{nhan}.plist")
with open(plist, "wb") as f:
    plistlib.dump(lich_mac, f)

# ---- Tự kiểm tra trước khi đem đi cài
doc_lai = plistlib.loads(plist.read_bytes())
kiem_tra = {
    "plist đọc lại được, đủ Label và ProgramArguments":
        {"Label", "ProgramArguments"} <= doc_lai.keys(),
    "mọi đường dẫn đều là đường dẫn đầy đủ":
        all(PurePosixPath(x).is_absolute() for x in doc_lai["ProgramArguments"])
        and win_py.is_absolute() and win_script.is_absolute(),
    "đường dẫn không có dấu cách":
        " " not in f"{win_py}{win_script}{MAC_THU_MUC}",
}

print("== lich/tao_lich_windows.cmd")
for d in cmd[2:]:
    print(d)
print(f"== lich/{plist.name}  (rút gọn)")
for d in plist.read_text(encoding="utf-8").splitlines()[3:-1]:
    print(d.replace("\t", "  "))
print("== Cài trên Mac (Terminal):")
print(f"cp lich/{plist.name} ~/Library/LaunchAgents/")
print(f"launchctl load ~/Library/LaunchAgents/{plist.name}")
print(f"launchctl start {nhan}      # chạy thử ngay")
print("launchctl list | grep xongviecsom  # cột giữa: mã thoát lần trước")
print("== Tự kiểm tra:")
for ten, dat in kiem_tra.items():
    print(f"  [{'ĐẠT' if dat else 'CHƯA ĐẠT'}] {ten}")
